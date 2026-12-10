#!/bin/bash
# LoRA tam öyrətmə — Slurm job. Göndərməzdən əvvəl qrupa yaz (eyni anda 1 slice)!
# İşlətmək (repo kökündən):  sbatch src/local_model/train.sbatch
# Kəsilsə (8 saat limiti):    RESUME=--resume sbatch src/local_model/train.sbatch
# GPU slice: Team Manual (səh. 7) — "gpu:1" rədd olunur; tam iş 2g.20gb, qısa test üçün debug slice: --gres=gpu:1g.20gb:1
# İkinci model: MODEL=meta-llama/Llama-3.2-3B-Instruct RUN=runs/lora_llama3b sbatch src/local_model/train.sbatch
# Data ~3.000 cüt (Hissə 2) -> 3 epoch.
#SBATCH --job-name=azsimple-lora
#SBATCH --gres=gpu:2g.20gb:1
#SBATCH --time=08:00:00
#SBATCH --output=runs/slurm-%j.out

set -e
MODEL=${MODEL:-Qwen/Qwen2.5-3B-Instruct}
RUN=${RUN:-runs/lora_qwen3b}

nvidia-smi
python src/local_model/train_lora.py \
  --model "$MODEL" \
  --train data/train/train.jsonl \
  --dev data/train/val.jsonl \
  --run "$RUN" \
  --epochs 3 --batch_size 4 --grad_accum 4 --max_len 1024 --grad_ckpt \
  --lr 2e-4 --r 16 --alpha 32 --save_every 100 --seed 42 $RESUME
