# AzSimple — Təqdimat Strukturu və Hissə 4 Slayd Qaralaması

**Koordinator:** Fariz (Hissə 4) · **Təhvil:** 18 dekabr 2026  
**Qayda:** Hər hissə öz slayd mətnini + 1–2 cədvəl/qrafikini bu şablona əlavə edir, sonra yekun slayd faylına (Google Slides / PowerPoint) yığılır.

---

## Slayd 1 — Problem (Hissə 4 · Fariz) ✅ Qaralama hazırdır

**Başlıq:** Azərbaycanca rəsmi mətnlər niyə oxunmur?
- **Real problem:** Qanun, bank müqaviləsi və rəsmi sənədlər orta hesabla **36+ sözlük cümlələrdən** ibarətdir; sözlərin **~37%-i 4+ hecalı** mürəkkəb terminlərdir.
- **Boşluq 1 (Data yoxdur):** MultiSim (12 dil) və TSAR kimi beynəlxalq benchmark-larda nə Azərbaycan dili, nə də türk dilləri var.
- **Boşluq 2 (Etibarlılıq ölçülməyib):** GPT / Gemini kimi modellərin Azərbaycanca hüquqi şərtləri (*"yalnız"*, *"istisna olmaqla"*, *"-dək"*) və rəqəmləri nə qədər itirdiyi bilinmir.
- **Boşluq 3 (Məxfilik):** Bank və dövlət sənədlərini xarici API-lərə göndərmək olmur — lokal işləyən model lazımdır.
- **Bizim 3 dayağımız:** (1) Sistemli LLM Benchmark · (2) 3 səviyyəli paralel dataset + klassifikator · (3) 10GB GPU-da QLoRA lokal model.

---

## Slayd 2 — Niyə sadəcə ChatGPT yox? (Hissə 2 · Yunis) ⏳ Gözlənilir
- “Daha yaxşı sadələşdirir” iddiası etmirik — əsas fərq: lokal işləyir, nəticələr ölçülə bilir, AZ təhsil standartlarına (1–4, 5–9, 10–11 sinif) kalibrasiya olunub.
- Hədəf istifadəçilər: banklar, dövlət qurumları, təhsil platformaları.

---

## Slayd 3 — Data: Korpus + Paralel Dataset + İnsan Yoxlaması (Hissə 1 & 2 · Leyla, Yunis) ⏳ Gözlənilir
- Korpus statistikası (`corpus_v1.jsonl` — Leyla)
- Paralel dataset həcmi, prompt iterasiyası (`v3→v5`), avtomatik qayda yoxlamaları (`checks.py`) və 300–500 nümunəlik insan yoxlaması (Yunis)

---

## Slayd 4 — Benchmark Nəticələri + Real Səhv Misalları (Hissə 3 · İlahə) ⏳ Gözlənilir
- 50 mürəkkəb mətn üzrə GPT / Gemini / Claude / DeepSeek / lokal model müqayisə cədvəli (SARI, BERTScore, səhv növləri)
- Ən təsirli 2–3 real səhv misalı (rəqəm itkisi, hüquqi şərtin atılması, halüsinasiya)

---

## Slayd 5 — Lokal Model: GPT Keyfiyyətinin Neçə Faizi? (Hissə 5 · Fatimə) ⏳ Gözlənilir
- Zero-shot (4 modelin sınağı: heç biri sadələşdirmir) → QLoRA fine-tune (`Qwen2.5-3B-Instruct`, `Llama-3.2-3B-Instruct`)
- Gold test nəticəsi və əsas rəqəm: **"Lokal model = GPT-nin X%-i"**

---

## Slayd 6 — Səviyyə Nəzarəti: Oxunaqlılıq və Klassifikator (Hissə 4 · Fariz) ✅ İlkin qaralama (final rəqəmlər yenilənəcək)

**Başlıq:** Model həqiqətən istənilən səviyyəyə sadələşdirirmi?
- **Azərbaycanca oxunaqlılıq göstəriciləri** (`parallel_v1.jsonl` üzərində monoton azalma):
  - Orijinal: **36.0 söz/cümlə** · 3.26 heca/söz · 36.8% uzun söz
  - `uşaq`: **7.4 söz/cümlə** · 2.71 heca/söz · 24.5% uzun söz
  - `yeniyetmə`: **11.4 söz/cümlə** · 2.94 heca/söz · 30.9% uzun söz
  - `ümumi`: **14.0 söz/cümlə** · 3.10 heca/söz · 33.8% uzun söz
- **Səviyyə klassifikatoru (`src/eval/level_classifier.py`):**
  - Baseline 1 (yalnız oxunaqlılıq + LogReg): 54.2% Acc / 51.1% Macro-F1
  - Baseline 2 (oxunaqlılıq + char 3–5 TF-IDF + LogReg): **64.6% Acc / 62.6% Macro-F1** *(ilkin split; `[TBD]` Leylanın `corpus_v1.jsonl` nəticəsi ilə yenilənəcək)*
- **Hədəf səviyyəyə düşmə faizi:** İlkin `parallel_v1` çıxışlarında ümumi **77.1%** (`uşaq`: 100%, `ümumi`: 87.5%, `yeniyetmə`: 43.8% — orta səviyyə ən çətin sərhəddir). `[TBD: benchmark + lokal model rəqəmləri]`

---

## Slayd 7 — Canlı Demo (Hissə 5 · Fatimə) ⏳ Gözlənilir
- Gradio interfeysi: mürəkkəb mətni yapışdır → səviyyə seç (`uşaq`/`yeniyetmə`/`ümumi`) → sadə mətn + oxunaqlılıq müqayisəsi.

---

## Slayd 8 — Məhdudiyyətlər və Növbəti Addım (Hissə 2 & 4 · Yunis, Fariz) ✅ Qaralama hazırdır

**Başlıq:** Məhdudiyyətlər və 2027 elmi məqalə yolu
- **Məhdudiyyətlər:**
  - Paralel dataset həcmi məhduddur (~2–3 min cüt) və əsasən sintetik generasiya + 300–500 insan yoxlamasına əsaslanır.
  - Səviyyə klassifikatorunda orta sinif (`yeniyetmə`) kənar siniflərlə kəsişir — daha böyük dərslik korpusu və XLM-R fine-tune ilə gücləndirilməlidir.
  - Avtomatik metriklər (SARI, BERTScore) hüquqi şərt itkilərini təkbaşına tutmur — qayda yoxlaması + insan qiymətləndirməsi vacibdir.
- **Növbəti addımlar (2027):**
  - Gold insan-yoxlamalı dataseti 1,000+ nümunəyə, paralel korpusu 10,000+ cütə genişləndirmək.
  - Hüquqi şərt/rəqəm saxlanması üçün xüsusi avtomatik yoxlayıcı (NLI / QA əsaslı fakt yoxlaması) əlavə etmək.
  - Layihəni tam elmi məqaləyə çevirib **TSAR** və ya **SIGTURK (2027)** seminarına təqdim etmək.
