#!/bin/bash
# AzSimple Hissə 3 — Benchmark-50 üzərində Açıq Modellərin Zero-Shot Qiymətləndirməsi (Team 5 GPU)
#
# İstifadə (serverdə ~/AzSimple kökündən; göndərməzdən əvvəl qrupa yaz — eyni anda 1 GPU slice!):
#   sbatch scripts/run_zeroshot_bench50.sbatch
#
# Qeydlər:
# - Team 5 ortaq mühiti: ~/venv (torch 2.11 + CUDA 12.8 + transformers + peft) və ~/hf_cache
# - Qwen2.5-3B-Instruct artıq ~/hf_cache-də hazırdır (~10-15 dəq 2g.20gb slice-da).
# - Llama-3.2-3B-Instruct gated modeldir: yalnız cache-də varsa və ya HF_TOKEN təyin olunubsa işləyir.
# - Əgər bert-score quraşdırılıbsa, bütün benchmark_*/outputs.jsonl faylları üçün GPU BERTScore(src)
#   (`eval.json`) da avtomatik hesablanır.
#
#SBATCH --job-name=azsimple-zs50
#SBATCH --gres=gpu:2g.20gb:1
#SBATCH --time=01:30:00
#SBATCH --output=runs/slurm-zs50-%j.out

set -euo pipefail

if [ -f "$HOME/venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  source "$HOME/venv/bin/activate"
fi

export HF_HOME="${HF_HOME:-$HOME/hf_cache}"
mkdir -p runs

echo "=== AzSimple Benchmark-50 Zero-Shot GPU Job ==="
echo "Host: $(hostname) | Date: $(date)"
echo "HF_HOME: $HF_HOME"
nvidia-smi --query-gpu=name,memory.total,memory.free --format=csv,noheader || nvidia-smi

DATA="data/benchmark/benchmark_50_sources.jsonl"
PROMPT="src/prompts/v4.txt"

echo ""
echo "[1/4] Qwen/Qwen2.5-3B-Instruct (zero-shot, v4 prompt) -> runs/benchmark_zeroshot_qwen3b"
python src/local_model/generate_lora.py \
  --model Qwen/Qwen2.5-3B-Instruct \
  --data "$DATA" \
  --prompt_file "$PROMPT" \
  --run runs/benchmark_zeroshot_qwen3b \
  --max_new_tokens 512 \
  --seed 42

echo ""
echo "[2/4] meta-llama/Llama-3.2-3B-Instruct (zero-shot, v4 prompt — yalnız cache/HF_TOKEN varsa)"
LLAMA_CACHE="$HF_HOME/hub/models--meta-llama--Llama-3.2-3B-Instruct"
if [ -d "$LLAMA_CACHE" ] || [ -n "${HF_TOKEN:-}" ] || [ -f "$HOME/.cache/huggingface/token" ] || [ -f "$HF_HOME/token" ]; then
  python src/local_model/generate_lora.py \
    --model meta-llama/Llama-3.2-3B-Instruct \
    --data "$DATA" \
    --prompt_file "$PROMPT" \
    --run runs/benchmark_zeroshot_llama3b \
    --max_new_tokens 512 \
    --seed 42
else
  echo "SKIP: Llama-3.2-3B-Instruct cache-də tapılmadı və HF_TOKEN təyin edilməyib."
  echo "      İşlətmək üçün: export HF_TOKEN=hf_... (və ya huggingface-cli login) və yenidən sbatch edin."
fi

echo ""
echo "[3/4] GPU BERTScore(src) (eval.json) və Səviyyə Klassifikatoru (level_eval.json)"
if python -c "import bert_score" 2>/dev/null; then
  for f in runs/benchmark_*/outputs.jsonl; do
    d="$(dirname "$f")"
    if [ ! -f "$d/eval.json" ]; then
      echo "  -> BERTScore: $f"
      python -m src.eval.evaluate_outputs \
        --pred "$f" \
        --bertscore-model xlm-roberta-base \
        --out "$d/eval.json"
    else
      echo "  -> artıq var: $d/eval.json"
    fi
  done
else
  echo "QEYD: 'bert_score' quraşdırılmayıb (pip install bert-score). BERTScore addımı keçildi."
fi

if [ -f "runs/level_classifier.joblib" ] && python -c "import sklearn, joblib" 2>/dev/null; then
  for f in runs/benchmark_*/outputs.jsonl; do
    d="$(dirname "$f")"
    if [ ! -f "$d/level_eval.json" ]; then
      echo "  -> Level classifier: $f"
      python -m src.eval.level_classifier evaluate \
        --model runs/level_classifier.joblib \
        --pred "$f" \
        --out "$d/level_eval.json"
    fi
  done
fi

echo ""
echo "[4/4] Benchmark cədvəllərinin, səhv taksonomiyasının və qrafiklərin yenilənməsi"
bash scripts/reproduce_benchmark.sh

echo ""
echo "=== TAMAMLANDI ($(date)) ==="
