# Hissə 5: Lokal model (LoRA fine-tune) və demo

**Məsul:** Fatimə · **Status:** Həftə 1: hazırlıq + 4 namizədin zero-shot sınağı bitib, model seçilib (6 dekabr). Tam fine-tune komandanın GPU-sunu gözləyir.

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

Öyrətmə datası Hissə 2-dən: `data/train/{train,val,test}.jsonl`, format `{id, domain, level, text, simple}`.
Smoke data (19 mətn, ~57 cüt) hazırdır; 500+ cüt 8 dek, tam train/val/test 12 dek. Ümumi həcm ~3.000 cüt (pulsuz Gemini kvotası; 10k minimumundan az — məqalədə əsaslandırılır), ona görə 3 epoch.

## Run-lar (`runs/`)
| Run | Nə edir | Nəticə |
|---|---|---|
| `baseline_identity/` | "Mətni dəyişmədən saxla" baseline-ı + oxunaqlılıq | Qanun: 23.7 söz/cümlə, 36.4% uzun söz; Bank: 30.9 söz/cümlə, 26.3% uzun söz |
| `zeroshot_Qwen2.5-0.5B-Instruct/` | v4 prompt ilə zero-shot, 2 mətn, CPU | 0.5B model sadələşdirmir, prompt-u təkrarlayır → fine-tune lazımdır |
| `lora_smoke_cpu/` | LoRA smoke test: 3 uydurma nümunə, 30 epoch, CPU | Loss 0.063 → 0.002; model kiçik subset-i overfit edə bilir (kod işləyir) |

Hər run-un qovluğunda `params.json` (model, parametrlər, seed, tarix) var.

## Zero-shot namizədlər və model seçimi (6 dek, Colab T4)
v4 prompt, 19 ortaq mətn × 3 səviyyə, `do_sample=False`, max_new_tokens=512. Çıxışlar: `runs/zeroshot_<model>/`.

| Model | Müşahidə | Markdown (usaq/yen/umumi, /19) |
|---|---|---|
| Qwen2.5-1.5B-Instruct (fp16) | Sadələşdirmir: prompt qaydalarını təkrarlayır, halüsinasiya, dil səhvləri | 1 / 5 / 1 |
| Qwen2.5-3B-Instruct (fp16) | Orijinalı demək olar köçürür, sonda şərh əlavə edir | 16 / 16 / 18 |
| Llama-3.2-3B-Instruct (fp16) | Orijinalı demək olar eynilə köçürür, format təmiz | 0 / 0 / 0 |
| gemma-2-2b-it (fp32, eager) | Köçürür, bəzən hissə atır (məna itkisi), `"""` dırnaqları | 0 / 0 / 0 |

Nəticə: heç bir namizəd zero-shot-da Azərbaycanca sadələşdirmir → fine-tune lazımdır.
Avtomatik "rəqəm itib" yoxlaması (5-9/19) əl ilə təsdiqlənməlidir (köçürən modellərdə də çıxır, şübhəlidir).

**Seçim:** əsas model **Qwen2.5-3B-Instruct** (Team Manual 20GB slice üçün yaddaş ölçüsünü bu model üçün verir; markdown vərdişi fine-tune ilə düzəlir),
ikinci model **Llama-3.2-3B-Instruct** (ən təmiz format; plan bonusu: 2 lokal modelin müqayisəsi).
Hər ikisinin fine-tune olunmamış zero-shot nəticəsi baseline kimi istifadə olunur.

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
Öyrətmədə qısa təlimat işlənir: `Mətni {səviyyə} səviyyəsi üçün sadələşdir:\n{mətn}` (Hissə 2 ilə razılaşdırılıb, 7 dek). Zero-shot və benchmark v4 ilə.

## Tam öyrətmə (GPU)
`train_lora.py` həm smoke test, həm tam öyrətmə üçündür: batch + gradient accumulation, max_len kəsmə,
dev loss (hər epoch), hər `--save_every` addımda checkpoint (adapter + optimizer + scheduler + RNG),
`--resume` ilə kəsildiyi yerdən davam (CPU-da yoxlanılıb: kəsilib-davam edən run fasiləsiz run ilə eyni nəticəni verir).
Hissə 2-nin train formatını (`{id, domain, level, text, simple}`) oxuyur; nested format train üçün işlədilmir (filtr yoxdur).
Slurm: `sbatch src/local_model/train.sbatch` (kəsilsə: `RESUME=--resume sbatch ...`). GPU: `--gres=gpu:2g.20gb:1` (Team Manual səh. 7; qısa test: `gpu:1g.20gb:1`).

## Benchmark-50 generasiyası (Hissə 3 cədvəli üçün)
`generate_lora.py`: adapterli (fine-tune) və ya adaptersiz (zero-shot) model ilə `data/benchmark/benchmark_50_sources.jsonl`
üzərində 3 səviyyəli çıxış → `runs/benchmark_<ad>/outputs.jsonl`, format `{id, domain, text, simple: {usaq, yeniyetme, umumi}}`.
- Fine-tune: `--model Qwen/Qwen2.5-3B-Instruct --adapter runs/lora_qwen3b --run runs/benchmark_lora_qwen3b` (qısa təlimatla, öyrətmədəki kimi)
- Zero-shot baseline eyni 50 mətndə: `--prompt_file src/prompts/v4.txt --run runs/benchmark_zeroshot_qwen3b` (adaptersiz)
- Yoxlamalar `data/train/val.jsonl` üzərində; test yalnız son nəticə üçün.

## Demo
Gradio: mətn → səviyyə seç → sadə mətn + oxunaqlılıq (əvvəl → sonra). Hazırda smoke-test adapteri ilə işləyir.

## Növbəti addımlar (GPU)
1. Zero-shot pilot çıxışları Hissə 3-ə (İlahə) vermək.
2. Hissə 2-nin ilk 500-1000 cütü ilə smoke test.
3. Tam fine-tune (sbatch, checkpoint + resume), gold test üzərində qiymətləndirmə, "GPT-nin %-i".

## AI istifadəsi
Kod Claude (Anthropic) köməyi ilə yazılıb; hər addım Fatimə tərəfindən işlədilib və yoxlanılıb.
