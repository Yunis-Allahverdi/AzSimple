"""AzSimple Hissə 3 — Chat interfeysi (ChatGPT / Gemini / Claude abunəliyi) üçün toplama aləti.

Plan PDF bölmə 10-a əsasən, API əvəzinə abunəlik chat interfeysindən (incognito / yeni chat)
istifadə etmək icazəlidir — əsas şərt bütün modellərə eyni `src/prompts/v4.txt` verilməsi
və xam çıxışların olduğu kimi saxlanmasıdır.

İş axını:
  1) Paketləri yarat (məs. hər faylda 5 mətn = 15 tapşırıq; yeni chat-da rahat yapışdırmaq üçün):
     python3 src/benchmark/chat_batch.py export --model chatgpt-5 --batch-size 5

  2) Hər `batch_XX_prompt.txt` faylını yeni/incognito chat-a yapışdır, cavabı
     `batch_XX_response.txt` faylına olduğu kimi saxla.

  3) Bütün cavabları yoxla və `runs/benchmark_<model>/outputs.jsonl` faylına yığ:
     python3 src/benchmark/chat_batch.py import --model chatgpt-5 --interface "ChatGPT Web (Plus)"
"""

import argparse
import json
import re
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
LEVELS = ["usaq", "yeniyetme", "umumi"]
LEVEL_NAMES = {"usaq": "uşaq", "yeniyetme": "yeniyetmə", "umumi": "ümumi"}

BLOCK_RE = re.compile(
    r"<<\\?<START\s+id=([a-z0-9_]+)\s+level=(usaq|yeniyetme|umumi)>>>\\?\s*(.*?)\s*<<\\?<END>>>",
    re.DOTALL,
)
PROMPT_TASK_RE = re.compile(r"^###\s+TAPŞIRIQ:\s+id=([a-z0-9_]+)\s+\|\s+level=(usaq|yeniyetme|umumi)\b", re.MULTILINE)
GEMINI_PAIR_RE = re.compile(r"<<>>\s*\n(.*?)\n\s*<<>>", re.DOTALL)


def unescape_clipboard_md(text: str) -> str:
    """Yalnız ChatGPT Copy düyməsinin əlavə etdiyi CommonMark escape-lərini (\\n, 11\\.) təmizləyir."""
    text = re.sub(r"\\\s*\n", "\n", text)
    text = re.sub(r"\\+$", "", text)
    text = re.sub(r"(?m)^(\d+)\\\.", r"\1.", text)
    return text.strip()


def cmd_export(args):
    sources = [json.loads(l) for l in open(args.sources, encoding="utf-8") if l.strip()]
    v4 = Path(args.prompt).read_text(encoding="utf-8")

    # Skip IDs already collected in runs/benchmark_<model>/outputs.jsonl
    run_out = ROOT / "runs" / f"benchmark_{args.model}" / "outputs.jsonl"
    done_ids = set()
    if run_out.exists() and not args.all:
        for l in open(run_out, encoding="utf-8"):
            if l.strip():
                done_ids.add(json.loads(l)["id"])

    todo = [s for s in sources if s["id"] not in done_ids]
    batch_dir = ROOT / "data" / "benchmark" / "chat_batches" / args.model
    batch_dir.mkdir(parents=True, exist_ok=True)

    # Extract shared v4 instructions (everything before "Mətn:")
    v4_rules = v4.split("Mətn:")[0].strip()

    n_batches = 0
    for start in range(0, len(todo), args.batch_size):
        chunk = todo[start : start + args.batch_size]
        n_batches += 1
        lines = [
            v4_rules,
            "",
            "---",
            "Aşağıda bir neçə müstəqil tapşırıq verilib. Hər tapşırığı özündən əvvəlki və sonrakı",
            "tapşırıqlardan TAM MÜSTƏQİL şəkildə, yuxarıdakı qaydalara və göstərilən SƏVİYYƏ-yə uyğun",
            "sadələşdir. Hər cavabı DƏQİQ aşağıdakı markerlərin arasında qaytar (başqa əlavə şərh yazma):",
            "",
            "<<<START id=ID level=LEVEL>>>",
            "<sadələşdirilmiş mətn>",
            "<<<END>>>",
            "---",
            "",
        ]
        for item in chunk:
            for lv in LEVELS:
                lines.append(f"### TAPŞIRIQ: id={item['id']} | level={lv} (SƏVİYYƏ: {LEVEL_NAMES[lv]})")
                lines.append(f'Mətn:\n"""{item["text"]}"""')
                lines.append(f"SƏVİYYƏ: {LEVEL_NAMES[lv]}")
                lines.append("")

        p_file = batch_dir / f"batch_{n_batches:02d}_prompt.txt"
        r_file = batch_dir / f"batch_{n_batches:02d}_response.txt"
        p_file.write_text("\n".join(lines), encoding="utf-8")
        if not r_file.exists():
            r_file.write_text("", encoding="utf-8")

    print(f"[OK] {len(todo)} mətn üçün {n_batches} paket yaradıldı (hər paketdə ≤{args.batch_size} mətn = {args.batch_size*3} cavab)")
    print(f"Qovluq: {batch_dir}")
    print("İstifadə: Hər `batch_XX_prompt.txt` mətnini yeni/incognito chat-a göndər, cavabı `batch_XX_response.txt`-ə yaz.")


def cmd_import(args):
    sources = [json.loads(l) for l in open(args.sources, encoding="utf-8") if l.strip()]
    src_by_id = {s["id"]: s for s in sources}
    batch_dir = ROOT / "data" / "benchmark" / "chat_batches" / args.model
    assert batch_dir.exists(), f"Paket qovluğu tapılmadı: {batch_dir}"

    run_tag = args.run_tag or args.model
    model_label = args.model_name or args.model
    collected = {}  # id -> {level: raw_text}
    # Preserve any previously imported outputs
    run_dir = ROOT / "runs" / f"benchmark_{run_tag}"
    out_path = run_dir / "outputs.jsonl"
    if out_path.exists() and not args.overwrite:
        for l in open(out_path, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                collected[r["id"]] = dict(r.get("simple", {}))

    resp_files = sorted(batch_dir.glob("batch_*_response.txt"))
    parsed_blocks = 0
    for rf in resp_files:
        txt = rf.read_text(encoding="utf-8")
        if not txt.strip():
            continue
        matches = list(BLOCK_RE.finditer(txt))
        if matches:
            for m in matches:
                item_id, lv, body = m.group(1), m.group(2), unescape_clipboard_md(m.group(3))
                if item_id not in src_by_id:
                    print(f"  [WARN] Naməlum id={item_id} ({rf.name}) — keçildi")
                    continue
                collected.setdefault(item_id, {})[lv] = body
                parsed_blocks += 1
        else:
            # Fallback for web UIs (e.g. Gemini) that strip <START ...> / <END> as HTML leaving <<>>
            pair_matches = list(GEMINI_PAIR_RE.finditer(txt))
            pf = rf.with_name(rf.name.replace("_response.txt", "_prompt.txt"))
            assert pf.exists(), f"Prompt faylı tapılmadı: {pf}"
            expected = PROMPT_TASK_RE.findall(pf.read_text(encoding="utf-8"))
            assert len(pair_matches) == len(expected), (
                f"{rf.name}: blok sayı uyğun gəlmir ({len(pair_matches)} != {len(expected)})"
            )
            for (item_id, lv), m in zip(expected, pair_matches):
                collected.setdefault(item_id, {})[lv] = m.group(1).strip()
                parsed_blocks += 1

    complete = []
    incomplete = []
    for s in sources:
        sid = s["id"]
        lv_dict = collected.get(sid, {})
        missing = [lv for lv in LEVELS if not lv_dict.get(lv, "").strip()]
        if not missing:
            complete.append({
                "id": sid,
                "source": s["source"],
                "domain": s["domain"],
                "src_level": "boyuk",
                "text": s["text"],
                "simple": {lv: lv_dict[lv] for lv in LEVELS},
                "model": model_label,
                "interface": args.interface,
                "prompt_version": "v4",
                "raw_unmodified": True,
                "verified": False,
                "notes": "",
                "created_at": datetime.now().astimezone().isoformat(timespec="seconds"),
            })
        else:
            incomplete.append((sid, missing))

    run_dir.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8") as f:
        for r in complete:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    params = {
        "model": model_label,
        "run_tag": run_tag,
        "interface": args.interface,
        "prompt_version": "v4",
        "raw_unmodified": True,
        "texts_done": len(complete),
        "texts_target": len(sources),
        "updated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    }
    (run_dir / "params.json").write_text(json.dumps(params, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Oxunan blok sayı: {parsed_blocks}")
    print(f"Tamamlanmış mətnlər: {len(complete)}/{len(sources)} -> {out_path}")
    if incomplete:
        print(f"Çatışmayan mətnlər: {len(incomplete)} (ilk 5: {incomplete[:5]})")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    pe = sub.add_parser("export")
    pe.add_argument("--model", required=True, help="məs: chatgpt, gemini, claude")
    pe.add_argument("--sources", default=str(ROOT / "data/benchmark/benchmark_50_sources.jsonl"))
    pe.add_argument("--prompt", default=str(ROOT / "src/prompts/v4.txt"))
    pe.add_argument("--batch-size", type=int, default=5, help="bir chat mesajında neçə mətn (standart: 5)")
    pe.add_argument("--all", action="store_true", help="artıq toplanmış ID-ləri də yenidən yarat")

    pi = sub.add_parser("import")
    pi.add_argument("--model", required=True, help="chat_batches/<model> qovluq adı")
    pi.add_argument("--run-tag", default=None, help="runs/benchmark_<run_tag> qovluq adı")
    pi.add_argument("--model-name", default=None, help="JSONL və params.json-da dəqiq model adı")
    pi.add_argument("--interface", default="web-chat-incognito")
    pi.add_argument("--overwrite", action="store_true")
    pi.add_argument("--sources", default=str(ROOT / "data/benchmark/benchmark_50_sources.jsonl"))

    args = p.parse_args()
    if args.cmd == "export":
        cmd_export(args)
    else:
        cmd_import(args)


if __name__ == "__main__":
    main()
