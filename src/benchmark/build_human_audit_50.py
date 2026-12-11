"""AzSimple Hissə 3 — 50 çıxışlıq kör (blinded) insan yoxlaması seçimi (PR #9 Sual #1).

Avtomatik/hibrid səhv taksonomiyası auditinin etibarlılığını ölçmək üçün bütün aktiv
Benchmark-50 modellərindən (GPT-6.2 Sol, Gemini Neon, DeepSeek-Chat, Qwen2.5-3B QLoRA)
domen (`qanun`, `bank`, `xeber`) və səviyyə (`usaq`, `yeniyetme`, `umumi`) üzrə balanslı
50 çıxış seçir (seed=42).

Avtomatik bayraqlar GİZLƏDİLİR (blinded) ki, İlahənin insan qiymətləndirməsi tam müstəqil olsun.
İlahə CSV-ni doldurduqdan sonra `python3 src/benchmark/compute_agreement.py` işlədilir.

İstifadə:
    python3 src/benchmark/build_human_audit_50.py
"""

import csv
import json
import random
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent

MODELS_QUOTA = [
    ("benchmark_gpt-6.2-sol-high", 13),
    ("benchmark_gemini-neon-high", 13),
    ("benchmark_deepseek-chat", 12),
    ("benchmark_lora_qwen3b", 12),
]

ERROR_COLS = [
    "mena_itkisi",
    "sert_istisna_atilib",
    "reqem_tarix_sehvi",
    "halusinasiya",
    "seviyyeye_uygun_deyil",
    "dil_sehvi_kalka",
]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    rng = random.Random(42)

    ann_dir = ROOT / "data" / "benchmark" / "annotations"
    selected = []

    for run_tag, quota in MODELS_QUOTA:
        csv_path = ann_dir / f"{run_tag}_annotations.csv"
        if not csv_path.exists():
            print(f"[SKIP] Tapılmadı: {csv_path}")
            continue
        rows = list(csv.DictReader(open(csv_path, encoding="utf-8-sig")))
        # Group by (domain, level) for balanced stratification
        buckets = defaultdict(list)
        for r in rows:
            buckets[(r["domain"], r["level"])].append(r)
        for b in buckets.values():
            rng.shuffle(b)

        # Round-robin across (domain, level) prioritizing a mix of flagged & clean items
        keys = sorted(buckets.keys())
        rng.shuffle(keys)
        picked = []
        idx = 0
        while len(picked) < quota and any(buckets[k] for k in keys):
            k = keys[idx % len(keys)]
            idx += 1
            if not buckets[k]:
                continue
            # Alternate picking an error-flagged vs clean row when possible
            want_err = (len(picked) % 2 == 0)
            cand_i = None
            for i, r in enumerate(buckets[k]):
                has_err = any(int(r.get(c) or 0) for c in ERROR_COLS)
                if has_err == want_err:
                    cand_i = i
                    break
            chosen = buckets[k].pop(cand_i if cand_i is not None else 0)
            chosen["_run_tag"] = run_tag
            picked.append(chosen)
        selected.extend(picked)

    rng.shuffle(selected)

    out_path = ROOT / "data" / "benchmark" / "human_audit_50.csv"
    fieldnames = [
        "audit_idx", "run_tag", "id", "domain", "level", "model",
        "original_text", "critical_elements", "model_output",
        *[f"human_{c}" for c in ERROR_COLS],
        "human_notes",
    ]
    with open(out_path, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for i, r in enumerate(selected, 1):
            w.writerow({
                "audit_idx": i,
                "run_tag": r["_run_tag"],
                "id": r["id"],
                "domain": r["domain"],
                "level": r["level"],
                "model": r["model"],
                "original_text": r["original_text"],
                "critical_elements": r["critical_elements"],
                "model_output": r["model_output"],
                **{f"human_{c}": "" for c in ERROR_COLS},
                "human_notes": "",
            })

    print(f"[OK] Kör insan yoxlaması faylı yaradıldı: {out_path} ({len(selected)} çıxış)")
    print("Model bölgüsü:", dict(Counter(r["_run_tag"] for r in selected)))
    print("Domen bölgüsü:", dict(Counter(r["domain"] for r in selected)))
    print("Səviyyə bölgüsü:", dict(Counter(r["level"] for r in selected)))
    print("Təlimat: Hər sətirdə `human_*` sütunlarına 0 (səhv yoxdur) və ya 1 (səhv var) yazın,")
    print("sonra işlədin: python3 src/benchmark/compute_agreement.py")


if __name__ == "__main__":
    main()
