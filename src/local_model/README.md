# Hissə 5: Lokal model (LoRA fine-tune) və demo

**Məsul:** Fatimə · **Status (15 dek):** zero-shot sınağı, model seçimi, smoke test (387 cüt) və sınaq run-ı (747 cüt) bitib; yekun data (train 1082 / val 132) ilə tam fine-tune Kaggle T4-də başa çatıb, benchmark-50 çıxışları alınıb.

## Məqsəd
Açıq 3B modeli (Qwen2.5-3B-Instruct) LoRA ilə Azərbaycanca mətn sadələşdirməyə öyrətmək
(uşaq / yeniyetmə / ümumi) və cavab vermək: lokal model GPT keyfiyyətinin neçə faizinə çatır?

## Data
Öyrətmə datası Hissə 2-dən (main): `data/train/{train,val,test}.jsonl`, format `{id, domain, level, text, simple}`.

| Fayl | Cüt | Mətn | İstifadə |
|---|---|---|---|
| `train.jsonl` | 1082 | 382 | öyrətmə |
| `val.jsonl` | 132 | 45 | dev loss, checkpoint seçimi, keyfiyyət yoxlaması |
| `test.jsonl` | 191 | 68 | yalnız son qiymətləndirmə (bir dəfə) |

Benchmark-50 (`data/benchmark/benchmark_50_sources.jsonl`) mətnləri train/val-da yoxdur (normallaşdırılmış mətn müqayisəsi ilə yoxlanılıb: üst-üstə 0).
Ümumi həcm 10k minimumundan azdır (pulsuz Gemini kvotası) — məqalədə əsaslandırılır; ona görə 3 epoch və kiçik LoRA.

## Model seçimi (zero-shot, 6 dek, Colab T4)
v4 prompt, 19 ortaq mətn × 3 səviyyə, `do_sample=False`, max_new_tokens=512. Çıxışlar: `runs/zeroshot_<model>/`.

| Model | Müşahidə | Markdown (usaq/yen/umumi, /19) |
|---|---|---|
| Qwen2.5-1.5B-Instruct | Sadələşdirmir: prompt qaydalarını təkrarlayır, halüsinasiya | 1 / 5 / 1 |
| Qwen2.5-3B-Instruct | Orijinalı demək olar köçürür, şərh əlavə edir | 16 / 16 / 18 |
| Llama-3.2-3B-Instruct | Orijinalı demək olar eynilə köçürür, format təmiz | 0 / 0 / 0 |
| gemma-2-2b-it | Köçürür, bəzən hissə atır (məna itkisi) | 0 / 0 / 0 |

Heç bir namizəd zero-shot-da sadələşdirmir → fine-tune lazımdır.
**Seçim:** əsas model **Qwen2.5-3B-Instruct** (20GB GPU slice-a sığır, gated deyil); ikinci model **Llama-3.2-3B-Instruct**.

## LoRA öyrətməsi (`train_lora.py`, `train.sbatch`)
| Parametr | Dəyər |
|---|---|
| Baza model | Qwen/Qwen2.5-3B-Instruct |
| LoRA r / alpha / dropout | 16 / 32 / 0.05, target `q/k/v/o_proj` |
| Öyrədilən parametr | 7.37M / 3.09B (0.24%) |
| Optimizer, lr | AdamW, 2e-4, 3% warmup + xətti azalma, grad clip 1.0 |
| Effektiv batch | 16 (batch 4 × grad_accum 4) |
| Epoch | 3 |
| max_len | 1024 token (heç bir nümunə kəsilmir) |
| Dəqiqlik | bf16 (A100), T4-də avtomatik fp16 |
| Seed | 42 |

Loss yalnız cavab tokenlərində (prompt -100 ilə maskalanır). Prompt (Hissə 2 ilə razılaşdırılıb, 7 dek): `Mətni {səviyyə} səviyyəsi üçün sadələşdir:\n{mətn}`.
Checkpoint hər 100 addımda və hər epoch sonunda (adapter + optimizer + scheduler + RNG); `--resume` kəsildiyi yerdən eyni nəticə ilə davam edir.

**Kurs serveri (Slurm, A100 MIG):**
```
source ~/venv/bin/activate && cd ~/AzSimple
export PYTHONUNBUFFERED=1
RUN=runs/lora_qwen3b sbatch src/local_model/train.sbatch          # tam iş: --gres=gpu:2g.20gb:1
RESUME=--resume RUN=runs/lora_qwen3b sbatch src/local_model/train.sbatch   # kəsilsə
```

**Kaggle (T4 16GB):** `pip install transformers==5.24.0 peft==0.22.0 accelerate==1.16.0`, sonra
```
python src/local_model/train_lora.py --model Qwen/Qwen2.5-3B-Instruct --train data/train/train.jsonl --dev data/train/val.jsonl \
  --run runs/lora_qwen3b --epochs 3 --batch_size 2 --grad_accum 8 --max_len 1024 --grad_ckpt --lr 2e-4 --r 16 --alpha 32 --save_every 100 --seed 42
```
(effektiv batch eyni = 16; yaddaş çatmasa `--load_in_4bit`, nəticədə qeyd olunur).

## Run-lar (`runs/`)
| Run | Data (train/val) | GPU | Vaxt | Dev loss (ep1 / ep2 / ep3) |
|---|---|---|---|---|
| `smoke_server_qwen3b` (10 dek) | 387 / 40 | A100 1g.20gb | 3.4 dəq | 0.805 (1 epoch) |
| `trial747_qwen3b` (11 dek) | 747 / 85 | A100 2g.20gb | 13.6 dəq | 0.764 / 0.732 / 0.733 |
| `lora_qwen3b` (yekun, 15 dek) | 1082 / 132 | Kaggle T4 16GB | 271.5 dəq | 0.750 / 0.715 / **0.713** |

Qeyd: Kaggle T4-də `torch` bf16 dəstəyini "var" kimi qaytardığı üçün run bf16 ilə getdi (`params.json`: `torch.bfloat16`) — T4-də bf16 emulyasiya olunur, ona görə öyrətmə ~4.5 saat çəkdi (A100-də ~20 dəq gözlənilirdi). Nəticəyə təsiri yoxdur.

Əvvəlki run-lar: `baseline_identity/` (qanun 23.7 söz/cümlə, 36.4% uzun söz; bank 30.9, 26.3%), `zeroshot_*` (yuxarıda), `lora_smoke_cpu/` (3 nümunə, loss 0.063 → 0.002).
Hər run qovluğunda `params.json` və `log.jsonl` var. Adapter faylları (`*.safetensors`) git-ə yüklənmir.

**Seçilmiş checkpoint:** `runs/lora_qwen3b/checkpoint-204` (ən kiçik dev loss 0.713, epoch 3; epoch 2 = 0.715, praktiki olaraq eyni). Onun adapteri repoda `runs/lora_qwen3b/adapter_model.safetensors` kimi saxlanılıb (30 MB).

## Generasiya və qiymətləndirmə (`generate_lora.py`)
```
python src/local_model/generate_lora.py --model Qwen/Qwen2.5-3B-Instruct --adapter runs/lora_qwen3b/checkpoint-<N> \
  --data data/benchmark/benchmark_50_sources.jsonl --run runs/benchmark_lora_qwen3b_server
```
Çıxış: `outputs.jsonl`, format `{id, domain, text, simple: {usaq, yeniyetme, umumi}, model, adapter, prompt}`; greedy (`do_sample=False`), max_new_tokens=512.
Zero-shot baseline eyni 50 mətndə: adaptersiz + `--prompt_file src/prompts/v4.txt`.

Benchmark-50 (150 çıxış), `src/benchmark/eval_all.py`, 15 dek. Təmiz% = rəqəm, qorunan söz, format və kopya yoxlamalarının hamısından keçən çıxışlar.

| Sistem | Təmiz% | Orta cümlə (söz) | Rəqəm itkisi | GPT-nin %-i (Təmiz%) |
|---|---|---|---|---|
| Identity baseline | 11.3 | 31.0 | 0.0 | 12% |
| Qwen2.5-3B zero-shot (v4) | 14.0 | 11.9 | 6.0 | 15% |
| Qwen2.5-3B + LoRA, pilot (387 cüt) | 26.0 | 18.1 | 5.3 | 28% |
| **Qwen2.5-3B + LoRA, yekun (1082 cüt)** | **40.0** | 13.7 | 8.7 | **44%** |
| Gemini 3.1 Flash-Lite (data müəllimi) | 68.0 | 10.9 | 2.0 | 74% |
| GPT (istinad) | 91.3 | 10.9 | 0.0 | 100% |

Səviyyə üzrə yekun LoRA Təmiz%: uşaq 18 / yeniyetmə 38 / ümumi 64. Data 2.8× artanda Təmiz% 26 → 40 qalxıb; rəqəm itkisi isə 5.3 → 8.7% artıb (ən çox uşaq səviyyəsində).
SARI və BERTScore(ref) gold istinadlar birləşəndən sonra əlavə olunur.

Metriklər Hissə 4-ün skripti ilə hesablanır. Gold test yalnız bir dəfə, sonda.

**Bilinən problem:** kiçik datada adapter bəzən cavabı "Açıqlama:" ilə başlayır və ya orijinalı az dəyişir (train-də belə cavab yoxdur). Yekun run-da benchmark-50 üzərində: 0 / 150 (problem tam data ilə aradan qalxıb).

## Demo (`demo.py`)
Gradio: mətn → səviyyə → sadə mətn + oxunaqlılıq (əvvəl → sonra). Generasiya benchmark-dakı ilə eynidir.
```
python src/local_model/demo.py --adapter runs/lora_qwen3b                          # yekun adapter (repoda)
python src/local_model/demo.py --adapter runs/lora_qwen3b/checkpoint-<N> --share  # Kaggle/Colab: ictimai link
```

## Oxunaqlılıq göstəriciləri (`common.py`)
Orta cümlə uzunluğu (söz), sözdə orta heca sayı (heca = sait), uzun söz faizi (≥4 heca).

## Versiyalar
`torch` (serverdə 2.11.0+cu128; Colab 2.14.1), `transformers==5.24.0`, `peft==0.22.0`, `accelerate==1.16.0`, `gradio==6.32.0`. Seed 42.

## AI istifadəsi
Kod Claude (Anthropic) köməyi ilə yazılıb; hər addım Fatimə tərəfindən işlədilib və yoxlanılıb.
