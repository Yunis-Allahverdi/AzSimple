#!/usr/bin/env bash
# AzSimple Hissə 3 — Bir komanda ilə benchmark nəticələrinin təkrarlanması (Reproducibility)
# İstifadə (repo kökündən): bash scripts/reproduce_benchmark.sh
set -euo pipefail

echo "=== 1) Benchmark 50 mənbə və baseline yoxlaması ==="
python3 src/benchmark/build_benchmark_50.py

echo "=== 2) Benchmark 50 qiymətləndirməsi (Overall / Domain / Level) ==="
REF_ARG=""
if [ -f "data/benchmark/gold_50.jsonl" ]; then
  REF_ARG="--ref data/benchmark/gold_50.jsonl"
fi
python3 src/benchmark/eval_all.py \
  --glob "runs/benchmark_*/outputs.jsonl" \
  $REF_ARG \
  --no-bertscore \
  --out-dir runs/benchmark_summary \
  --title "AzSimple Benchmark 50 — Vahid Nəticələr"

echo "=== 3) Pilot 19 açıq zero-shot modellər (normallaşdırılmış) ==="
python3 src/benchmark/eval_all.py \
  --glob "runs/pilot19_*/outputs.jsonl" \
  --ref data/generated/parallel_v0.jsonl \
  --no-bertscore \
  --out-dir runs/pilot19_summary \
  --title "AzSimple Pilot 19 — Açıq Zero-Shot Modellər (Normallaşdırılmış)"

echo "=== 4) 6-kateqoriyalı səhv taksonomiyası auditi və vahid benchmark_50.jsonl ==="
python3 src/benchmark/populate_audit.py
python3 src/benchmark/annotate.py summarize --dir data/benchmark/annotations
python3 src/benchmark/export_benchmark_50.py

echo "=== 5) Məqalə və Slayd qrafikləri + LaTeX cədvəli ==="
python3 src/benchmark/make_report_assets.py \
  --summary runs/benchmark_summary/summary.json \
  --out-dir report/figures

echo "=== 6) Gold-a qarşı SARI (data/gold/gold.jsonl, 182 sətir) ==="
python3 src/gold/merge_gold.py
python3 src/benchmark/eval_all.py \
  --ref data/gold/gold.jsonl \
  --no-bertscore \
  --sari-backend builtin \
  --out-dir runs/benchmark_gold \
  --title "AzSimple — Gold-a qarşı (SARI ref)"

echo "=== HAZIRDIR ==="
