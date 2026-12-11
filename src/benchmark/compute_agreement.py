"""AzSimple Hissə 3 — İnsan vs Avtomatik/Hibrid Audit Uyğunluq və Cohen's Kappa hesablayıcısı.

İlahə `data/benchmark/human_audit_50.csv` faylını doldurduqdan sonra bu skript:
  - Hər 6 səhv kateqoriyası + `any_serious_error` + `any_error` üzrə:
    * Razılıq faizi (Percent Agreement %)
    * Cohen's Kappa (κ)
    * Avtomatik/hibrid skrininqin Precision / Recall / F1 göstəriciləri
  hesablayır və `runs/benchmark_summary/human_validation_agreement.{md,json}` fayllarına yazır.

İstifadə:
    python3 src/benchmark/compute_agreement.py
"""

import argparse
import csv
import json
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

ERROR_COLS = [
    "mena_itkisi",
    "sert_istisna_atilib",
    "reqem_tarix_sehvi",
    "halusinasiya",
    "seviyyeye_uygun_deyil",
    "dil_sehvi_kalka",
]
SERIOUS_COLS = [
    "mena_itkisi",
    "sert_istisna_atilib",
    "reqem_tarix_sehvi",
    "halusinasiya",
    "dil_sehvi_kalka",
]


def binary_metrics(y_human: list[int], y_auto: list[int]) -> dict:
    n = len(y_human)
    if n == 0:
        return {"n": 0}
    tp = sum(1 for h, a in zip(y_human, y_auto) if h == 1 and a == 1)
    tn = sum(1 for h, a in zip(y_human, y_auto) if h == 0 and a == 0)
    fp = sum(1 for h, a in zip(y_human, y_auto) if h == 0 and a == 1)
    fn = sum(1 for h, a in zip(y_human, y_auto) if h == 1 and a == 0)

    po = (tp + tn) / n
    p_h1 = (tp + fn) / n
    p_a1 = (tp + fp) / n
    pe = p_h1 * p_a1 + (1 - p_h1) * (1 - p_a1)
    kappa = (po - pe) / (1 - pe) if abs(1 - pe) > 1e-9 else 1.0

    prec = tp / (tp + fp) if (tp + fp) > 0 else (1.0 if (tp + fn) == 0 else 0.0)
    rec = tp / (tp + fn) if (tp + fn) > 0 else 1.0
    f1 = 2 * prec * rec / (prec + rec) if (prec + rec) > 0 else 0.0

    return {
        "n": n,
        "tp": tp, "tn": tn, "fp": fp, "fn": fn,
        "agreement_pct": round(100.0 * po, 1),
        "cohen_kappa": round(kappa, 3),
        "precision": round(100.0 * prec, 1),
        "recall": round(100.0 * rec, 1),
        "f1": round(100.0 * f1, 1),
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser()
    p.add_argument("--human", default=str(ROOT / "data/benchmark/human_audit_50.csv"))
    p.add_argument("--auto-dir", default=str(ROOT / "data/benchmark/annotations"))
    args = p.parse_args()

    # Load auto annotations indexed by (run_tag, id, level)
    auto_map = {}
    for cf in sorted(Path(args.auto_dir).glob("*_annotations.csv")):
        run_tag = cf.name.replace("_annotations.csv", "")
        for r in csv.DictReader(open(cf, encoding="utf-8-sig")):
            auto_map[(run_tag, r["id"], r["level"])] = r

    human_rows = list(csv.DictReader(open(args.human, encoding="utf-8-sig")))
    scored = []
    for r in human_rows:
        vals = [r.get(f"human_{c}", "").strip() for c in ERROR_COLS]
        if any(v in ("0", "1") for v in vals):
            # Treat blank on a partially scored row as 0 only if all 6 are filled
            if all(v in ("0", "1") for v in vals):
                scored.append(r)

    if not scored:
        print("Hələ doldurulmuş sətir yoxdur. `data/benchmark/human_audit_50.csv` faylında")
        print("hər sətir üçün 6 `human_*` sütununa 0 və ya 1 yazdıqdan sonra yenidən işlədin.")
        sys.exit(0)

    report = {"date": datetime.now().isoformat(timespec="seconds"), "scored_rows": len(scored), "total_rows": len(human_rows), "metrics": {}}
    lines = [
        "# AzSimple Hissə 3 — İnsan vs Hibrid Audit Uyğunluğu",
        f"*Tarix: {datetime.now().strftime('%Y-%m-%d %H:%M')} · Yoxlanılmış çıxış: {len(scored)}/{len(human_rows)}*",
        "",
        "| Kateqoriya | N | Razılıq % | Cohen's κ | Precision | Recall | F1 | TP/TN/FP/FN |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]

    for col in ERROR_COLS:
        yh, ya = [], []
        for r in scored:
            ar = auto_map.get((r["run_tag"], r["id"], r["level"]))
            if not ar:
                continue
            yh.append(int(r[f"human_{col}"]))
            ya.append(int(ar.get(col) or 0))
        m = binary_metrics(yh, ya)
        report["metrics"][col] = m
        lines.append(
            f"| `{col}` | {m['n']} | **{m['agreement_pct']:.1f}%** | {m['cohen_kappa']:.3f} | "
            f"{m['precision']:.1f}% | {m['recall']:.1f}% | {m['f1']:.1f}% | {m['tp']}/{m['tn']}/{m['fp']}/{m['fn']} |"
        )

    for grp_name, cols in [("any_serious_error", SERIOUS_COLS), ("any_error", ERROR_COLS)]:
        yh, ya = [], []
        for r in scored:
            ar = auto_map.get((r["run_tag"], r["id"], r["level"]))
            if not ar:
                continue
            yh.append(int(any(int(r[f"human_{c}"]) == 1 for c in cols)))
            ya.append(int(any(int(ar.get(c) or 0) == 1 for c in cols)))
        m = binary_metrics(yh, ya)
        report["metrics"][grp_name] = m
        lines.append(
            f"| **`{grp_name}`** | {m['n']} | **{m['agreement_pct']:.1f}%** | **{m['cohen_kappa']:.3f}** | "
            f"{m['precision']:.1f}% | {m['recall']:.1f}% | {m['f1']:.1f}% | {m['tp']}/{m['tn']}/{m['fp']}/{m['fn']} |"
        )

    out_dir = ROOT / "runs" / "benchmark_summary"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "human_validation_agreement.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    (out_dir / "human_validation_agreement.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
