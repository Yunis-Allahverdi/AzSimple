"""AzSimple Hissə 3 — Bütün benchmark modellərinin vahid qiymətləndirməsi və cədvəl generatoru.

Farizin `src/eval/` paketi + Yunisin `src/checks.py` qaydaları + xam format səs-küyü
(markdown code fence ``` və \"\"\" dırnaqları daxil) üzərindən bütün modelləri:
  - ÜMUMİ (overall)
  - DOMEN ÜZRƏ (`qanun`, `bank`, `xeber`) — Track 2 məcburi tələbi
  - SƏVİYYƏ ÜZRƏ (`usaq`, `yeniyetme`, `umumi`) — Track 2 məcburi tələbi
müqayisə edir, JSON və Markdown cədvəlləri saxlayır.

Gold istinad faylı (`--ref`) veriləndə SARI və (istəyə görə) BERTScore da avtomatik hesablanır.

İstifadə:
  # Benchmark 50 üzərində bütün `runs/benchmark_*/outputs.jsonl` run-larını ölç:
  python3 src/benchmark/eval_all.py --glob "runs/benchmark_*/outputs.jsonl" --no-bertscore

  # Pilot 19 (Hissə 5-in normallaşdırılmış 4 açıq modeli + identity) üzərində ölç:
  python3 src/benchmark/eval_all.py --glob "runs/pilot19_*/outputs.jsonl" --ref data/generated/parallel_v0.jsonl --no-bertscore --out-dir runs/pilot19_summary
"""

import argparse
import glob
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT))

from src.checks import check_level, level_problems
from src.eval.evaluate_outputs import evaluate_group, load_records
from src.eval.readability import LEVELS

RAW_EXTRA_NOISE_RE = re.compile(r"```|\"\"\"")


def extended_rule_stats(rows: list[dict]) -> dict:
    if not rows:
        return {}
    n = len(rows)
    ext_format = 0
    exact_copy = 0
    for r in rows:
        pred = r["pred"].strip()
        src = r["text"].strip()
        c = check_level(src, pred, r["level"])
        if c["format_noise"] or RAW_EXTRA_NOISE_RE.search(pred):
            ext_format += 1
        if pred == src:
            exact_copy += 1
    return {
        "raw_format_noise_rate": round(100.0 * ext_format / n, 2),
        "exact_copy_rate": round(100.0 * exact_copy / n, 2),
    }


def eval_one_file(pred_path: Path, ref_recs, use_bertscore: bool, bertscore_model: str, sari_backend: str) -> dict:
    pred_recs = load_records(str(pred_path))
    rows = []
    if ref_recs is not None:
        keys = sorted(set(pred_recs.keys()) & set(ref_recs.keys()))
        for k in keys:
            p, r = pred_recs[k], ref_recs[k]
            rows.append({
                "id": p["id"], "level": p["level"], "domain": p["domain"] or r["domain"],
                "text": r["text"] or p["text"], "pred": p["simple"], "ref": r["simple"],
                "model": p["model"],
            })
    else:
        for k in sorted(pred_recs.keys()):
            p = pred_recs[k]
            rows.append({
                "id": p["id"], "level": p["level"], "domain": p["domain"],
                "text": p["text"], "pred": p["simple"], "ref": None, "model": p["model"],
            })

    if not rows:
        return {"run": pred_path.parent.name, "matched_pairs": 0}

    has_ref = ref_recs is not None
    if use_bertscore:
        from src.eval.metrics import compute_bertscore_per_item
        bs_src = compute_bertscore_per_item([r["pred"] for r in rows], [r["text"] for r in rows], model_type=bertscore_model)
        for r, b in zip(rows, bs_src):
            r["bs_src"] = b
        if has_ref:
            bs_ref = compute_bertscore_per_item([r["pred"] for r in rows], [r["ref"] for r in rows], model_type=bertscore_model)
            for r, b in zip(rows, bs_ref):
                r["bs_ref"] = b

    by_level = defaultdict(list)
    by_domain = defaultdict(list)
    for r in rows:
        by_level[r["level"]].append(r)
        by_domain[r["domain"]].append(r)

    def _pack(group_rows):
        g = evaluate_group(group_rows, has_ref=has_ref, use_bertscore=use_bertscore,
                           bertscore_model=bertscore_model, sari_backend=sari_backend)
        g["extra"] = extended_rule_stats(group_rows)
        return g

    out = {
        "run": pred_path.parent.name,
        "model": sorted({r["model"] for r in rows if r["model"]})[0] if any(r["model"] for r in rows) else pred_path.parent.name,
        "matched_pairs": len(rows),
        "texts": len({r["id"] for r in rows}),
        "has_ref": has_ref,
        "overall": _pack(rows),
        "by_level": {lv: _pack(by_level[lv]) for lv in LEVELS if lv in by_level},
        "by_domain": {dom: _pack(by_domain[dom]) for dom in sorted(by_domain)},
    }

    # Mövcud `level_eval.json` (Hissə 4 klassifikatoru) və `eval.json` (GPU BERTScore) varsa avtomatik daxil et
    level_eval_path = pred_path.parent / "level_eval.json"
    if level_eval_path.exists():
        le = json.loads(level_eval_path.read_text(encoding="utf-8"))
        out["overall"]["level_hit_rate"] = le.get("overall_target_hit_rate")
        for lv, info in le.get("by_target_level", {}).items():
            if lv in out["by_level"]:
                out["by_level"][lv]["level_hit_rate"] = info.get("hit_rate")

    pre_eval_path = pred_path.parent / "eval.json"
    if not use_bertscore and pre_eval_path.exists():
        pe = json.loads(pre_eval_path.read_text(encoding="utf-8"))
        if pe.get("overall", {}).get("count") == out["overall"]["count"]:
            if "bertscore_vs_source" in pe.get("overall", {}):
                out["overall"]["bertscore_vs_source"] = pe["overall"]["bertscore_vs_source"]
            for lv in LEVELS:
                if lv in out["by_level"] and "bertscore_vs_source" in pe.get("by_level", {}).get(lv, {}):
                    out["by_level"][lv]["bertscore_vs_source"] = pe["by_level"][lv]["bertscore_vs_source"]
            for dom in out["by_domain"]:
                if "bertscore_vs_source" in pe.get("by_domain", {}).get(dom, {}):
                    out["by_domain"][dom]["bertscore_vs_source"] = pe["by_domain"][dom]["bertscore_vs_source"]

    return out


def make_markdown(results: list[dict], title: str) -> str:
    has_ref = any(r.get("has_ref") for r in results)
    has_bs = any("bertscore_vs_source" in r.get("overall", {}) for r in results)
    has_lvl_hit = any("level_hit_rate" in r.get("overall", {}) for r in results)

    def _table(section_key: str, subkey: str | None = None) -> list[str]:
        headers = ["Model", "N"]
        if has_ref:
            headers.append("SARI")
        if has_bs and has_ref:
            headers.append("BS(ref)")
        if has_bs:
            headers.append("BS(src)")
        headers += ["Cümlə (söz)", "Heca/söz", "Uzun%", "Sıxılma", "Təmiz%", "Rəqəm!%", "Söz!%", "Format!%", "Kopya%"]
        if has_lvl_hit and section_key != "by_domain":
            headers.append("Səviyyə%")
        out = ["| " + " | ".join(headers) + " |", "|" + "|".join(["---"] * len(headers)) + "|"]
        for r in results:
            g = r["overall"] if subkey is None else r.get(section_key, {}).get(subkey)
            if not g:
                continue
            rp, rc, ex = g["readability_pred"], g["rule_checks"], g["extra"]
            row = [f"`{r['run']}`", str(g["count"])]
            if has_ref:
                row.append(f"{g['sari']['sari']:.2f}" if "sari" in g else "—")
            if has_bs and has_ref:
                row.append(f"{g['bertscore_vs_ref']['f1']:.2f}" if "bertscore_vs_ref" in g else "—")
            if has_bs:
                row.append(f"{g['bertscore_vs_source']['f1']:.2f}" if "bertscore_vs_source" in g else "—")
            row += [
                f"{rp['avg_sentence_len']:.1f}",
                f"{rp['avg_syllables_per_word']:.2f}",
                f"{rp['long_word_ratio']:.1f}%",
                f"{rp['compression_ratio']:.2f}",
                f"{rc['clean_rate']:.1f}%",
                f"{rc['missing_numbers_rate']:.1f}%",
                f"{rc['missing_words_rate']:.1f}%",
                f"{ex['raw_format_noise_rate']:.1f}%",
                f"{ex['exact_copy_rate']:.1f}%",
            ]
            if has_lvl_hit and section_key != "by_domain":
                lv_hit = g.get("level_hit_rate")
                row.append(f"{lv_hit:.1f}%" if lv_hit is not None else "—")
            out.append("| " + " | ".join(row) + " |")
        return out

    lines = [f"# {title}", f"*Tarix: {datetime.now().strftime('%Y-%m-%d %H:%M')}*", ""]
    lines.append("## 1. Ümumi Nəticələr (Overall)")
    lines.extend(_table("overall"))
    lines.append("")

    all_domains = sorted({d for r in results for d in r.get("by_domain", {})})
    if all_domains:
        lines.append("## 2. Domen Üzrə Nəticələr (Track 2 Tələbi)")
        for dom in all_domains:
            lines.append(f"\n### Domen: `{dom}`")
            lines.extend(_table("by_domain", dom))
        lines.append("")

    lines.append("## 3. Səviyyə Üzrə Nəticələr (Track 2 Tələbi)")
    for lv in LEVELS:
        if any(lv in r.get("by_level", {}) for r in results):
            lines.append(f"\n### Səviyyə: `{lv}`")
            lines.extend(_table("by_level", lv))
    lines.append("")
    return "\n".join(lines)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--glob", default="runs/benchmark_*/outputs.jsonl")
    p.add_argument("--ref", default=None)
    p.add_argument("--no-bertscore", action="store_true")
    p.add_argument("--bertscore-model", default="xlm-roberta-base")
    p.add_argument("--sari-backend", choices=["auto", "easse", "evaluate", "builtin"], default="auto")
    p.add_argument("--out-dir", default="runs/benchmark_summary")
    p.add_argument("--title", default="AzSimple Hissə 3 — Benchmark Nəticələri")
    args = p.parse_args()

    files = sorted(Path(x) for x in glob.glob(str(ROOT / args.glob)))
    assert files, f"Fayl tapılmadı: {args.glob}"

    ref_recs = load_records(str(ROOT / args.ref)) if args.ref else None
    results = []
    for f in files:
        print(f"Qiymətləndirilir: {f.relative_to(ROOT)} ...")
        r = eval_one_file(f, ref_recs, not args.no_bertscore, args.bertscore_model, args.sari_backend)
        if r.get("matched_pairs", 0) > 0:
            results.append(r)

    out_dir = ROOT / args.out_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "summary.json").write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")
    md = make_markdown(results, args.title)
    (out_dir / "summary.md").write_text(md, encoding="utf-8")
    print("\n" + md)
    print(f"Saxlanıldı: {out_dir / 'summary.md'} və {out_dir / 'summary.json'}")


if __name__ == "__main__":
    main()
