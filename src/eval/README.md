# `src/eval/` — Ortaq qiymətləndirmə paketi (Hissə 4)

Hissə 3 (Benchmark) və Hissə 5 (Lokal model) bütün modelləri **eyni skriptlə** ölçmək üçün bu paketdən istifadə edir.

## Nəyi ölçür?
1. **SARI (0–100):** sadələşdirmənin əsas metriki (`keep`, `add`, `delete` komponentləri ilə). `easse` və ya Hugging Face `evaluate` quraşdırılıbsa onları işlədir; əks halda Xu et al. (2016) alqoritminin daxili pure-Python tətbiqi avtomatik işə düşür.
2. **BERTScore (0–100):** çoxdilli transformer (`xlm-roberta-base` və ya `bert-base-multilingual-cased`) ilə semantik oxşarlıq (həm istinada, həm orijinal mətnə qarşı).
3. **Azərbaycanca oxunaqlılıq göstəriciləri:**
   - Orta cümlə uzunluğu (söz / cümlə)
   - Sözdə orta heca sayı (AZ dilində heca sayı = sait sayı)
   - Uzun söz faizi (≥ 4 hecalı sözlər)
   - Sıxılma nisbəti (`compression_ratio`: sadə / orijinal söz sayı)
4. **Qayda yoxlamaları (`src/checks.py`):** rəqəm itkisi, qorunan sözlər (`yalnız`, `istisna`, `-dək` və s.), uzun cümlə, format səs-küyü və istinad saxlanması.

## Quraşdırma
Oxunaqlılıq, qaydalar və daxili SARI əlavə paket tələb etmir. BERTScore və xarici SARI üçün:

```bash
pip install bert-score evaluate easse
```

## İstifadə nümunələri

### 1. İstinad (gold test) faylına qarşı tam qiymətləndirmə
```bash
python -m src.eval.evaluate_outputs \
  --pred runs/zeroshot_Qwen2.5-1.5B-Instruct/outputs.jsonl \
  --ref data/train/test.jsonl \
  --out runs/zeroshot_Qwen2.5-1.5B-Instruct/eval.json
```

### 2. Sürətli CPU yoxlaması (BERTScore olmadan)
```bash
python -m src.eval.evaluate_outputs \
  --pred runs/baseline_identity/outputs.jsonl \
  --ref data/generated/parallel_v1.jsonl \
  --no-bertscore
```

### 3. İstinad olmadan (yalnız oxunaqlılıq + qaydalar)
```bash
python -m src.eval.evaluate_outputs \
  --pred data/generated/parallel_v1.jsonl \
  --no-bertscore
```

### 4. Yalnız Azərbaycanca oxunaqlılıq cədvəli
```bash
python -m src.eval.readability data/generated/parallel_v1.jsonl
```

### 5. Səviyyə klassifikatoru (`level_classifier.py`)
Mətni `usaq` / `yeniyetme` / `umumi` səviyyələrinə təsnif edir və model çıxışlarının **"istənilən səviyyəyə düşdümü?"** faizini ölçür.

```bash
# A) Leylanın korpusu üzərində öyrətmə (avtomatik stratified split + 5-fold CV)
python -m src.eval.level_classifier train \
  --corpus data/corpus_v1.jsonl \
  --features combined \
  --out-model runs/level_classifier.joblib \
  --out-metrics runs/level_classifier_metrics.json

# B) Ayrı train/val/test faylları ilə öyrətmə
python -m src.eval.level_classifier train \
  --train data/train/train.jsonl \
  --val data/train/val.jsonl \
  --test data/train/test.jsonl \
  --features combined \
  --out-model runs/level_classifier.joblib

# C) Model çıxışlarını yoxlama ("istənilən səviyyəyə düşdümü?" faizi)
python -m src.eval.level_classifier evaluate \
  --model runs/level_classifier.joblib \
  --pred runs/zeroshot_Qwen2.5-3B-Instruct/outputs.jsonl \
  --out runs/zeroshot_Qwen2.5-3B-Instruct/level_eval.json

# D) Tək mətn üzərində proqnoz
python -m src.eval.level_classifier predict \
  --model runs/level_classifier.joblib \
  --text "Dövlət orqanı iş qaydalarına nəzarət edir."
```

## Dəstəklənən JSONL formatları
- **Çoxsəviyyəli:** `{"id": "...", "domain": "qanun", "text": "...", "simple": {"usaq": "...", "yeniyetme": "...", "umumi": "..."}}`
- **Təksəviyyəli:** `{"id": "...", "domain": "qanun", "level": "uşaq", "text": "...", "simple": "..."}`
