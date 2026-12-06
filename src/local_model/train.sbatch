#!/bin/bash
# LoRA tam öyrətmə — Slurm job. Göndərməzdən əvvəl qrupa yaz (eyni anda 1 slice)!
# İşlətmək (repo kökündən):  sbatch src/local_model/train.sbatch
# Kəsilsə (8 saat limiti):    RESUME=--resume sbatch src/local_model/train.sbatch
# Partition / GPU adı Team Manual-a görə yoxlanmalıdır.
#SBATCH --job-name=azsimple-lora
#SBATCH --gres=gpu:1
#SBATCH --time=08:00:00
#SBATCH --output=runs/slurm-%j.out

set -e
MODEL=${MODEL:-Qwen/Qwen2.5-3B-Instruct}
RUN=${RUN:-runs/lora_qwen3b_v1}

nvidia-smi
python src/local_model/train_lora.py \
  --model "$MODEL" \
  --train data/parallel_v1_train.jsonl \
  --dev data/parallel_v1_dev.jsonl \
  --run "$RUN" \
  --epochs 2 --batch_size 4 --grad_accum 4 --max_len 1024 --grad_ckpt \
  --lr 2e-4 --r 16 --alpha 32 --save_every 200 --seed 42 $RESUME
