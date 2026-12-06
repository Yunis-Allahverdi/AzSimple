# Hissə 5: Lokal model (LoRA fine-tune) və demo

**Məsul:** Fatimə · **Status:** GPU-suz hazırlıq bitib (6 dekabr), GPU mərhələsi gözləyir.

## Məqsəd
1-3B açıq modeli (Qwen2.5-Instruct) LoRA ilə Azərbaycanca mətn sadələşdirməyə öyrətmək
(uşaq / yeniyetmə / ümumi) və cavab vermək: lokal model GPT keyfiyyətinin neçə faizinə çatır?

## Data
`data/` qovluğu git-ə yüklənmir (.gitignore). Smoke test üçün 3 uydurma nümunə: `src/local_model/smoke_3.jsonl`.

| Fayl | Nədir |
|---|---|
| `data/raw/qanun.txt`, `data/raw/bank.txt` | Komandanın ortaq pilot mətnləri (15 qanun + 4 bank maddəsi) |
| `data/pilot_19.jsonl` | Eyni 19 mətn ortaq JSONL formatında (id: `law_001`…`law_015`, `bank_001`…`bank_004`) |
| `src/prompts/v4.txt` | Ortaq prompt (zero-shot üçün) |

Öyrətmə datası Hissə 2-dən (parallel_v1.jsonl), gold test set Həftə 2-də gələcək.

## Run-lar (`runs/`)
| Run | Nə edir | Nəticə |
|---|---|---|
| `baseline_identity/` | "Mətni dəyişmədən saxla" baseline-ı + oxunaqlılıq | Qanun: 23.7 söz/cümlə, 36.4% uzun söz; Bank: 30.9 söz/cümlə, 26.3% uzun söz |
| `zeroshot_Qwen2.5-0.5B-Instruct/` | v4 prompt ilə zero-shot, 2 mətn, CPU | 0.5B model sadələşdirmir, prompt-u təkrarlayır → fine-tune lazımdır |
| `lora_smoke_cpu/` | LoRA smoke test: 3 uydurma nümunə, 30 epoch, CPU | Loss 0.063 → 0.002; model kiçik subset-i overfit edə bilir (kod işləyir) |

Hər run-un qovluğunda `params.json` (model, parametrlər, seed, tarix) var.

## Oxunaqlılıq göstəriciləri
- orta cümlə uzunluğu (söz),
- sözdə orta heca sayı (AZ-də heca = sait sayı),
- uzun söz faizi (≥4 heca).

SARI və BERTScore Hissə 4-ün metrik skripti ilə, gold set gələndə hesablanacaq.

## Necə işlətmək (Colab)
1. Drive-da `AzSimple/data`, `AzSimple/prompts` qovluqlarını yarat, faylları yüklə.
2. `pip install -r requirements.txt` (repo kökündə)
3. Notebook xanalarını sıra ilə işlət: JSONL → baseline → zero-shot → LoRA → demo.

Seed: 42. Generasiya: `do_sample=False` (deterministik).

Versiyalar (Colab, 6 dek): `torch==2.14.1`, `transformers==5.24.0`, `peft==0.22.0`, `accelerate==1.16.0`, `gradio==6.32.0`.
GPU serverində torch CUDA 12.8 build ilə: `pip install torch --index-url https://download.pytorch.org/whl/cu128`.

## LoRA parametrləri (smoke test)
`r=8, lora_alpha=16, lora_dropout=0.05, target_modules=q/k/v/o_proj, lr=1e-3, AdamW`.
Öyrətmədə qısa təlimat işlənir: `Mətni {səviyyə} səviyyəsi üçün sadələşdir:\n{mətn}`.
Son format Hissə 2 ilə razılaşdırılacaq.

## Demo
Gradio: mətn → səviyyə seç → sadə mətn + oxunaqlılıq (əvvəl → sonra). Hazırda smoke-test adapteri ilə işləyir.

## Növbəti addımlar (GPU)
1. Qwen2.5-1.5B və 3B zero-shot, 19 mətn × 3 səviyyə → pilot çıxışlar Hissə 3-ə.
2. Hissə 2-nin ilk 500-1000 cütü ilə smoke test.
3. Tam fine-tune (sbatch, checkpoint + resume), gold test üzərində qiymətləndirmə, "GPT-nin %-i".

## AI istifadəsi
Kod Claude (Anthropic) köməyi ilə yazılıb; hər addım Fatimə tərəfindən işlədilib və yoxlanılıb.
