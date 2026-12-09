"""AzSimple Hissə 3 — 6-kateqoriyalı Səhv Taksonomiyası Annotasiya və Xülasə Aləti.

Rəsmi 6 səhv növü (Plan PDF bölmə 6 & Farizin `report/paper_draft.md` III-C):
  1. mena_itkisi            — Məna itkisi (o cümlədən sitatın aidiyyətinin itməsi, səbəb-nəticə gücləndirməsi)
  2. sert_istisna_atilib    — Şərt/istisna atılıb, sahəsi daralıb/genişlənib və ya şərt icazəyə çevrilib
  3. reqem_tarix_sehvi      — Rəqəm, faiz, məbləğ, müddət və ya tarix itib / dəyişib
  4. halusinasiya           — Mətndə olmayan məlumat və ya icazəsiz "yalnız/mütləq" əlavəsi
  5. seviyyeye_uygun_deyil  — Səviyyəyə uyğun deyil (çox mürəkkəb, cümlə limiti pozulub və ya orijinalın kopyası)
  6. dil_sehvi_kalka        — Qrammatik səhv və ya türk/rus kalkası

İstifadə:
  # 1) Annotasiya şablonu (CSV) yarat — avtomatik `checks.py` bayraqları ilə əvvəlcədən doldurulur:
  python3 src/benchmark/annotate.py prepare --pred runs/benchmark_deepseek-chat/outputs.jsonl

  # 2) CSV-də doldurulmuş annotasiyaları JSONL-ə çevir və model/domen/səviyyə üzrə səhv cədvəlini çıxar:
  python3 src/benchmark/annotate.py summarize --dir data/benchmark/annotations
"""

import argparse
import csv
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
from checks import LEVELS, check_level, level_problems

ERROR_COLS = [
    "mena_itkisi",
    "sert_istisna_atilib",
    "reqem_tarix_sehvi",
    "halusinasiya",
    "seviyyeye_uygun_deyil",
    "dil_sehvi_kalka",
]
RAW_EXTRA_NOISE_RE = re.compile(r"```|\"\"\"")


def cmd_prepare(args):
    sources = {
        json.loads(l)["id"]: json.loads(l)
        for l in open(args.sources, encoding="utf-8")
        if l.strip()
    }
    pred_path = Path(args.pred)
    rows = [json.loads(l) for l in open(pred_path, encoding="utf-8") if l.strip()]
    run_name = pred_path.parent.name

    out_dir = ROOT / "data" / "benchmark" / "annotations"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_csv = out_dir / f"{run_name}_annotations.csv"

    fieldnames = [
        "id", "domain", "level", "model",
        "original_text", "critical_elements", "model_output",
        "auto_flags", "format_noise",
        *ERROR_COLS,
        "severity_1_to_3", "top10_candidate", "notes",
    ]

    with open(out_csv, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            src_meta = sources.get(r["id"], {})
            crit = src_meta.get("critical_elements", {})
            crit_str = " | ".join(
                filter(None, [
                    "NUM: " + ",".join(crit.get("numbers_dates", [])) if crit.get("numbers_dates") else "",
                    "PROT: " + ",".join(crit.get("protected_words", [])) if crit.get("protected_words") else "",
                    "NOTES: " + " ; ".join(crit.get("manual_notes", [])) if crit.get("manual_notes") else "",
                ])
            )
            for lv in LEVELS:
                out_txt = r.get("simple", {}).get(lv, "")
                c = check_level(r["text"], out_txt, lv)
                probs = level_problems(c)
                fmt = int(c["format_noise"] or bool(RAW_EXTRA_NOISE_RE.search(out_txt)))
                is_copy = out_txt.strip() == r["text"].strip()
                w.writerow({
                    "id": r["id"],
                    "domain": r["domain"],
                    "level": lv,
                    "model": r.get("model", run_name),
                    "original_text": r["text"],
                    "critical_elements": crit_str,
                    "model_output": out_txt,
                    "auto_flags": " ".join(probs) if probs else "OK",
                    "format_noise": fmt,
                    # Pre-fill obvious automated hits as hints (human annotator verifies/edits!)
                    "mena_itkisi": 1 if not c["attribution_ok"] else 0,
                    "sert_istisna_atilib": 1 if c["missing_words"] else 0,
                    "reqem_tarix_sehvi": 1 if c["missing_numbers"] else 0,
                    "halusinasiya": 1 if c["added_words"] else 0,
                    "seviyyeye_uygun_deyil": 1 if (is_copy or c["long_sentences"] > 0) else 0,
                    "dil_sehvi_kalka": 0,
                    "severity_1_to_3": "",
                    "top10_candidate": "",
                    "notes": "",
                })
    print(f"[OK] Annotasiya cədvəli yaradıldı: {out_csv} ({len(rows) * 3} sətir)")
    print("Qeyd: Avtomatik bayraqlar ilkin kömək kimi doldurulub — hər sətir İlahə tərəfindən yoxlanmalıdır.")


def cmd_summarize(args):
    ann_dir = Path(args.dir)
    csv_files = sorted(ann_dir.glob("*_annotations.csv"))
    assert csv_files, f"Annotasiya CSV tapılmadı: {ann_dir}"

    all_rows = []
    for cf in csv_files:
        with open(cf, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                all_rows.append(r)

    jsonl_out = ROOT / "data" / "benchmark" / "error_annotations.jsonl"
    with open(jsonl_out, "w", encoding="utf-8") as f:
        for r in all_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    by_model = defaultdict(list)
    for r in all_rows:
        by_model[r["model"]].append(r)

    lines = ["# AzSimple Hissə 3 — Səhv Taksonomiyası Nəticələri", ""]
    header = "| Model | N | " + " | ".join(ERROR_COLS) + " | Format! | Any Error% |"
    sep = "|" + "|".join(["---"] * (len(ERROR_COLS) + 4)) + "|"
    lines.extend([header, sep])

    for model, mrows in sorted(by_model.items()):
        n = len(mrows)
        counts = {c: sum(int(r.get(c) or 0) for r in mrows) for c in ERROR_COLS}
        fmt = sum(int(r.get("format_noise") or 0) for r in mrows)
        any_err = sum(1 for r in mrows if any(int(r.get(c) or 0) for c in ERROR_COLS))
        cols = [f"`{model}`", str(n)]
        cols += [f"{100.0 * counts[c] / n:.1f}%" for c in ERROR_COLS]
        cols += [f"{100.0 * fmt / n:.1f}%", f"{100.0 * any_err / n:.1f}%"]
        lines.append("| " + " | ".join(cols) + " |")

    top10 = [r for r in all_rows if str(r.get("top10_candidate", "")).strip().lower() in ("1", "yes", "true", "x")]
    if top10:
        lines.extend(["", f"## Seçilmiş Səhv Misalları ({len(top10)} namizəd)", ""])
        for i, r in enumerate(top10[:10], 1):
            errs = [c for c in ERROR_COLS if int(r.get(c) or 0)]
            lines.append(f"### Misal {i}: `{r['id']}` ({r['domain']} / {r['level']}) — `{r['model']}`")
            lines.append(f"- **Səhv növləri:** {', '.join(errs)}")
            lines.append(f"- **Orijinal:** {r['original_text']}")
            lines.append(f"- **Model çıxışı:** {r['model_output']}")
            if r.get("notes"):
                lines.append(f"- **İzah:** {r['notes']}")
            lines.append("")

    md_out = ROOT / "runs" / "benchmark_summary" / "error_taxonomy_summary.md"
    md_out.parent.mkdir(parents=True, exist_ok=True)
    md_out.write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))
    print(f"\nSaxlanıldı: {jsonl_out} və {md_out}")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("prepare")
    pp.add_argument("--pred", required=True)
    pp.add_argument("--sources", default=str(ROOT / "data/benchmark/benchmark_50_sources.jsonl"))

    ps = sub.add_parser("summarize")
    ps.add_argument("--dir", default=str(ROOT / "data/benchmark/annotations"))

    args = p.parse_args()
    if args.cmd == "prepare":
        cmd_prepare(args)
    else:
        cmd_summarize(args)


if __name__ == "__main__":
    main()
