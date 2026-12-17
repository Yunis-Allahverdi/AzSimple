# AzSimple — Azərbaycan dili üçün neyron mətn sadələşdirmə

AI Academy · Deep Learning (DLE-AI-202) Final Project · Track 2 (Applied / Domain Research)

Mürəkkəb Azərbaycanca hüquqi, bank və xəbər mətnlərini üç oxucu səviyyəsinə sadələşdiririk: **uşaq** (1–4-cü siniflər, cümlə ≤12 söz), **yeniyetmə** (5–9-cu siniflər, ≤18 söz) və **ümumi** (≤25 söz). Əsas şərt: rəqəmlər, tarixlər, şərtlər və istisnalar itməməlidir.

Layihənin üç hissəsi var:
1. **Dataset:** 1,405 paralel cüt (495 mənbə bəndi; qanunvericilik, xəbər, bank). Train 1,082 / val 132 / test 191, benchmark ilə üst-üstə düşmə yoxdur.
2. **Benchmark-50:** 50 mətn × 3 səviyyə. GPT, Gemini, DeepSeek və açıq modellərin qiymətləndirilməsi, 6 kateqoriyalı səhv taksonomiyası, 182 sətirlik insan tərəfindən yoxlanmış gold.
3. **Lokal model:** Qwen2.5-3B-Instruct + LoRA. Məxfi sənədlər üçün tam oflayn işləyir.

## Əsas nəticələr (Benchmark-50, N=150)
| Sistem | Təmiz% | Rəqəm itkisi% | SARI (gold) |
|---|---:|---:|---:|
| Identity (mətni kopyalamaq) | 11.3 | 0.0 | 49.4 |
| Qwen2.5-3B zero-shot | 14.0 | 6.0 | 40.7 |
| Qwen2.5-3B QLoRA, pilot (387 cüt) | 26.0 | 5.3 | 43.9 |
| **Qwen2.5-3B LoRA, yekun (1,082 cüt)** | **40.0** | **8.7** | **46.1** |
| DeepSeek-chat | 38.0 | 0.7 | 54.9 |
| Gemini 3.1 Flash-Lite (data müəllimi) | 68.0 | 2.0 | — |
| GPT-6.2 Sol (High) | 91.3 | 0.0 | 51.7 |
| Gemini Neon (High) | 93.3 | 0.0 | 53.4 |

Yekun lokal model GPT-nin Təmiz% göstəricisinin **~44%-nə** çatır. Hər üç səviyyə hədəf uzunluqdadır və format səhvi 0/150-dir. Tək referanslı SARI bu şəraitdə modelləri ayırd etmir (identity > LoRA). Ətraflı şərh: `report/paper_draft.md`, bölmə IV–V.

## Struktur
- `src/prompts/` — v4 prompt (dataset və benchmark üçün eyni), `notes.md` (v1→v5 inkişafı, v4/v5 ablation)
- `src/build_sources.py`, `src/generate.py`, `src/checks.py`, `src/export_train.py` — data pipeline (mənbə → Gemini → qırmızı xətt yoxlaması → split)
- `src/corpus/` — səviyyə korpusu skriptləri, `DATA_CARD.md`
- `src/benchmark/` — Benchmark-50, audit, qiymətləndirmə və qrafiklər
- `src/eval/` — SARI, BERTScore, oxunaqlılıq, səviyyə klassifikatoru
- `src/local_model/` — zero-shot, LoRA öyrətmə, generasiya, demo (ətraflı: `src/local_model/README.md`)
- `src/gold/` — gold cədvəllərinin yaradılması və birləşdirilməsi
- `data/` — mənbələr, generasiya, train/val/test, benchmark, gold (git-dədir)
- `runs/` — bütün run-ların logları, parametrləri, çıxışları və xülasələri
- `report/` — IEEE məqalə, `presentation/` — slaydlar

## Quraşdırma
```bash
python -m venv venv && source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
```
Data generasiyası üçün `.env` faylında `GEMINI_API_KEY` lazımdır (pulsuz tier kifayətdir). Qiymətləndirmə və demo üçün API açarı lazım deyil.

## Nəticələrin reproduksiyası
**1. Bütün benchmark cədvəlləri, audit, qrafiklər və gold SARI** (GPU lazım deyil, repodakı çıxışlardan):
```bash
bash scripts/reproduce_benchmark.sh
```
Nəticələr: `runs/benchmark_summary/`, `runs/benchmark_gold/` və `report/figures/`.

**2. Dataset** (Gemini API, pulsuz kvota, ~3 gün):
```bash
python src/build_sources.py
python src/generate.py --sources data/sources/sources.jsonl
python src/export_train.py
```

**3. Yekun LoRA** (Kaggle T4 16GB, ~4.5 saat; A100-də ~20 dəq):
```bash
python src/local_model/train_lora.py --model Qwen/Qwen2.5-3B-Instruct --train data/train/train.jsonl --dev data/train/val.jsonl \
  --run runs/lora_qwen3b --epochs 3 --batch_size 2 --grad_accum 8 --max_len 1024 --grad_ckpt --lr 2e-4 --r 16 --alpha 32 --save_every 100 --seed 42
```
Ən yaxşı checkpoint `checkpoint-204`-dür (dev loss 0.713). Benchmark-50 çıxışları üçün `src/local_model/generate_lora.py` istifadə olunur, bax: `src/local_model/README.md`.

**4. Demo** (Gradio, oflayn):
```bash
python src/local_model/demo.py --adapter runs/lora_qwen3b
```
Yekun adapter (`checkpoint-204`, 30 MB) repodadır: `runs/lora_qwen3b/adapter_model.safetensors`. Baza model (Qwen2.5-3B-Instruct) ilk işə salmada Hugging Face-dən avtomatik yüklənir. Aralıq checkpoint-lər git-də deyil.

Bütün run-lar `seed=42` ilə, greedy decoding (`do_sample=False`) ilə aparılıb.

## Komanda
| Hissə | Üzv |
|---|---|
| 1. Səviyyə korpusu | Leyla Əliyeva |
| 2. Paralel dataset | Yunis Allahverdi |
| 3. Benchmark və səhv taksonomiyası | İlahə Qədirli |
| 4. Metriklər, səviyyə klassifikatoru, məqalə | Fariz İsgəndərli |
| 5. Lokal model (LoRA) və demo | Fatimə Kazımlı |

Ətraflı bölgü: `contribution_report.md`.

## Lisenziya və data qeydləri
- Mənbələr: LocalDoc/azerbaijan_legislation (Apache-2.0), LocalDoc/news_azerbaijan (CC BY-NC 4.0). Buna görə dataset yalnız **qeyri-kommersiya** məqsədlər üçündür.
- Dərslik mətnləri müəllif hüququna görə nə istifadə olunub, nə də paylaşılıb.
- Sadələşdirilmiş mətn hüquqi və ya maliyyə məsləhəti deyil.
