"""AzSimple Hissə 3 — 6-kateqoriyalı Səhv Taksonomiyası Annotasiya və Xülasə Aləti.

Rəsmi 6 səhv növü (Plan PDF bölmə 6 & Farizin `report/paper_draft.md` III-C):
  1. mena_itkisi            — Məna itkisi (o cümlədən sitatın aidiyyətinin itməsi, səbəb-nəticə gücləndirməsi)
  2. sert_istisna_atilib    — Şərt/istisna atılıb, sahəsi daralıb/genişlənib və ya şərt icazəyə çevrilib
  3. reqem_tarix_sehvi      — Rəqəm, faiz, məbləğ, müddət və ya tarix itib / dəyişib
  4. halusinasiya           — Mətndə olmayan məlumat, səhv termin izahı və ya icazəsiz "yalnız/mütləq" əlavəsi
  5. seviyyeye_uygun_deyil  — Səviyyəyə uyğun deyil (cümlə limiti pozulub, izahsız termin, və ya orijinalın kopyası)
  6. dil_sehvi_kalka        — Qrammatik səhv və ya türk/rus kalkası

İstifadə:
  python3 src/benchmark/annotate.py prepare --pred runs/benchmark_deepseek-chat/outputs.jsonl
  python3 src/benchmark/annotate.py summarize --dir data/benchmark/annotations
"""

import argparse
import csv
import json
import re
import sys
from collections import defaultdict
from datetime import datetime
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
        "id", "domain", "level", "model", "suite",
        "original_text", "critical_elements", "model_output",
        "auto_flags", "format_noise",
        *ERROR_COLS,
        "severity_1_to_3", "top10_candidate", "notes",
    ]
    suite = "pilot19" if run_name.startswith("pilot19_") else "benchmark50"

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
                    "suite": suite,
                    "original_text": r["text"],
                    "critical_elements": crit_str,
                    "model_output": out_txt,
                    "auto_flags": " ".join(probs) if probs else "OK",
                    "format_noise": fmt,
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


def _agg_rows(rows: list[dict]) -> dict:
    n = len(rows)
    if n == 0:
        return {"count": 0}
    rates = {c: round(100.0 * sum(int(r.get(c) or 0) for r in rows) / n, 1) for c in ERROR_COLS}
    counts = {c: sum(int(r.get(c) or 0) for r in rows) for c in ERROR_COLS}
    fmt = round(100.0 * sum(int(r.get("format_noise") or 0) for r in rows) / n, 1)
    any_err = round(100.0 * sum(1 for r in rows if any(int(r.get(c) or 0) for c in ERROR_COLS)) / n, 1)
    serious_cols = ["mena_itkisi", "sert_istisna_atilib", "reqem_tarix_sehvi", "halusinasiya", "dil_sehvi_kalka"]
    serious_err = round(100.0 * sum(1 for r in rows if any(int(r.get(c) or 0) for c in serious_cols)) / n, 1)
    return {
        "count": n,
        "rates": rates,
        "counts": counts,
        "format_noise_rate": fmt,
        "any_error_rate": any_err,
        "serious_error_rate": serious_err,
    }


def _render_table(by_model: dict[str, dict]) -> list[str]:
    header = "| Model | N | Məna itkisi | Şərt/İstisna | Rəqəm/Tarix | Halüsinasiya | Səviyyə | Dil/Kalka | Format! | Ciddi Səhv% | Ümumi Səhv% |"
    sep = "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|"
    lines = [header, sep]
    for model, st in by_model.items():
        if st["count"] == 0:
            continue
        r = st["rates"]
        lines.append(
            f"| `{model}` | {st['count']} | {r['mena_itkisi']:.1f}% | {r['sert_istisna_atilib']:.1f}% | "
            f"{r['reqem_tarix_sehvi']:.1f}% | {r['halusinasiya']:.1f}% | {r['seviyyeye_uygun_deyil']:.1f}% | "
            f"{r['dil_sehvi_kalka']:.1f}% | {st['format_noise_rate']:.1f}% | "
            f"**{st['serious_error_rate']:.1f}%** | {st['any_error_rate']:.1f}% |"
        )
    return lines


def cmd_summarize(args):
    ann_dir = Path(args.dir)
    csv_files = sorted(ann_dir.glob("*_annotations.csv"))
    assert csv_files, f"Annotasiya CSV tapılmadı: {ann_dir}"

    all_rows = []
    for cf in csv_files:
        with open(cf, encoding="utf-8-sig") as f:
            for r in csv.DictReader(f):
                if not r.get("suite"):
                    r["suite"] = "pilot19" if cf.name.startswith("pilot19_") else "benchmark50"
                all_rows.append(r)

    jsonl_out = ROOT / "data" / "benchmark" / "error_annotations.jsonl"
    with open(jsonl_out, "w", encoding="utf-8") as f:
        for r in all_rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    summary_json = {"generated_at": datetime.now().isoformat(timespec="seconds"), "suites": {}}
    lines = [
        "# AzSimple Hissə 3 — 6-Kateqoriyalı Səhv Taksonomiyası Nəticələri",
        f"*Tarix: {datetime.now().strftime('%Y-%m-%d %H:%M')} · Cəmi audit edilən çıxış: {len(all_rows)}*",
        "",
        "> **Qeyd:** `Ciddi Səhv%` = səviyyə uyğunsuzluğu istisna olmaqla, məna itkisi, şərt/istisna, rəqəm/tarix, halüsinasiya və ya dil/kalka səhvi olan çıxışların payı. `Ümumi Səhv%` = 6 kateqoriyadan hər hansı biri.",
        "",
    ]

    for suite_key, suite_title in [
        ("benchmark50", "Benchmark-50: Kommersiya Modelləri (50 mətn × 3 səviyyə = 150 çıxış/model)"),
        ("pilot19", "Pilot-19: Açıq Zero-Shot Modellər (19 mətn × 3 səviyyə = 57 çıxış/model)"),
    ]:
        srows = [r for r in all_rows if r["suite"] == suite_key]
        if not srows:
            continue
        models = sorted({r["model"] for r in srows})
        domains = sorted({r["domain"] for r in srows})

        overall = {m: _agg_rows([r for r in srows if r["model"] == m]) for m in models}
        by_domain = {
            d: {m: _agg_rows([r for r in srows if r["model"] == m and r["domain"] == d]) for m in models}
            for d in domains
        }
        by_level = {
            lv: {m: _agg_rows([r for r in srows if r["model"] == m and r["level"] == lv]) for m in models}
            for lv in LEVELS
        }
        summary_json["suites"][suite_key] = {
            "overall": overall,
            "by_domain": by_domain,
            "by_level": by_level,
        }

        lines.append(f"## {suite_title}")
        lines.append("")
        lines.append("### Ümumi (Overall)")
        lines.extend(_render_table(overall))
        lines.append("")

        lines.append("### Domen üzrə (Track 2)")
        for d in domains:
            lines.append(f"\n#### Domen: `{d}`")
            lines.extend(_render_table(by_domain[d]))
        lines.append("")

        lines.append("### Səviyyə üzrə (Track 2)")
        for lv in LEVELS:
            lines.append(f"\n#### Səviyyə: `{lv}`")
            lines.extend(_render_table(by_level[lv]))
        lines.append("")

    out_dir = ROOT / "runs" / "benchmark_summary"
    out_dir.mkdir(parents=True, exist_ok=True)
    md_out = out_dir / "error_taxonomy_summary.md"
    js_out = out_dir / "error_taxonomy_summary.json"
    md_out.write_text("\n".join(lines), encoding="utf-8")
    js_out.write_text(json.dumps(summary_json, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Yazıldı: {jsonl_out}, {md_out}, {js_out}")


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
