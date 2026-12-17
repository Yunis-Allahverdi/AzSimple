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

## Slayd 4 — Benchmark Nəticələri + Real Səhv Misalları (Hissə 3 · İlahə) ✅ Tam hazırdır *(Yekun LoRA + Gold SARI daxildir)*

**Başlıq:** Hazır modellər Azərbaycanca hüquqi və bank mətnlərində harada səhv edir?
- **Benchmark-50** (20 `qanun` + 15 real 2026 `bank` [ABB / Rabitabank / PAŞA Bank] + 15 `xəbər`; **0% train/val sızması**; **150 çıxış/model**) + **Pilot-19** (4 açıq zero-shot = 228 çıxış; **cəmi 1,128 audit edilmiş çıxış**):
  - **Tier 1 (High-Reasoning Kommersiya):** `Gemini Neon (High)` **93.3% təmiz** · `68.0%` səviyyə · `0.7%` ciddi səhv · `BS(src) 93.26` · Gold SARI `53.4` | `GPT-6.2 Sol (High)` **91.3% təmiz** · `66.7%` səviyyə · `0.0%` ciddi səhv · `BS(src) 91.68` · Gold SARI `51.7`.
  - **Tier 2 (Standart Kommersiya API):** `Gemini 3.1 Flash-Lite` (müəllim) **68.0% təmiz** | `deepseek-chat` **38.0% təmiz** · `40.7%` səviyyə · `BS(src) 95.82` · `70.0%` ümumi səhv · Gold SARI `54.9` (`bank`-da **`24.4%` təmiz**).
  - **Eyni Benchmark-50 üzərində 3-mərhələli Lokal `Qwen2.5-3B` artımı (`0 → 387 → 1,082` cüt):**
    - *Zero-Shot (`v4`):* **14.0% təmiz** · **86.0% format səs-küyü** · **96.7% ümumi səhv** · Gold SARI `40.7` · sıra tərs (`uşaq 13.6 > ümumi 11.0`).
    - *Pilot QLoRA (387 cüt):* **26.0% təmiz** · **Format `0.0%`** · **82.0% ümumi səhv** · Gold SARI `43.9` · sıra bərpa (`15.9 < 19.0 < 19.5`).
    - ***Yekun `bf16` LoRA (1,082 cüt, `ckpt-204`, `dev_loss=0.713`):*** **40.0% təmiz = GPT-6.2-nin `44%`-i (`40.0/91.3`) və öz müəlliminin `59%`-i** *(kommersiya `deepseek-chat`-ə (`38.0%`) yaxın, `bank`-da `35.6%` vs `24.4%`)* · **64.0% ümumi səhv** · Gold SARI **`46.1`** · **Format `0.0%`**, `"Açıqlama:"` `0/150` · **bütün 3 səviyyə hədəf limitdə** (`uşaq 10.4` ≤12 · `yeniyetmə 14.3` ≤18 · `ümumi 16.4` ≤25)! *(Qalan trade-off: `8.7%` rəqəm / `9.3%` qorunan söz itkisi — əsasən `bank` və `uşaq`.)*
  - **Əsas Track 2 tapıntısı:** Bütün modellər üçün ən çətin domen **`bank`** (`GPT 86.7%`, `Gemini 82.2%`, `LoRA Final 35.6%`, `DeepSeek 24.4%`, `ZS-Qwen3B 4.4%`) və ən riskli səviyyə **`uşaq`**dır. Tək-istinadlı Gold SARI-də kopyalama (`49.4`) modeli üstələdiyi üçün əsas meyar **`Təmiz%` + 6-kateqoriyalı hibrid səhv auditidir**.
- **Təqdimat üçün 3 ən təsirli real səhv misalı** (`data/benchmark/top10_errors.md` + `report/figures/fig4_error_taxonomy.svg`):
  1. **İstisnanın tərsinə çevrilməsi (`Llama-3.2-3B`, Əmək Məc. m.16):** *"müvafiq işi olmadığı"* → ***"yox deyil"*** (ikiqat inkarla hüquqi şərt 180° çevrilib); `gemma-2-2b` isə **"yolverilməzdir"** hökmünü tam silib.
  2. **Yanlış maliyyə tərifi və bənd itkisi (`deepseek-chat`, ABB bənd 27.16 & 27.18):** *güzəşt müddəti* (faizsiz dövr) → ***"kreditin qaytarılması üçün əlavə vaxt"***; `27.15/27.16` bənd nömrələri silinib, *"həmin bənddə"* istinadı boşda qalıb.
  3. **Hüquqi müddət və şərt itkisi (`deepseek-chat`, PAŞA Bank bənd 4.3 & Rabitabank 4.45):** məcburi *"7 iş günündən gec olmayaraq"* bildiriş → qeyri-müəyyən *"gecikmədən"* + *"7 iş günü içində"* türk kalkası; 30 günlük imtina istisnasına icazəsiz *"yalnız"* əlavəsi.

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
- **Benchmark-50 üzrə “istənilən səviyyəyə düşdümü?” faizi** (150 çıxış / model, `combined` klassifikator):
  - `Gemini Neon (High)`: **68.0%** (`uşaq`: 42% · `yeniyetmə`: 92% · `ümumi`: 70%)
  - `GPT-6.2 Sol (High)`: **66.7%** (`uşaq`: 66% · `yeniyetmə`: 52% · `ümumi`: 82%)
  - `DeepSeek-Chat`: **40.7%** (`uşaq`: 40% · `yeniyetmə`: 44% · `ümumi`: 38%)
  - `Qwen2.5-3B QLoRA` *(387-cütlük pilot, ep2)*: **35.3%** (`uşaq`: 14% · `yeniyetmə`: 54% · `ümumi`: 38%) — `identity` bazasından (`uşaq`: 2% → 14%, `ümumi`: 12% → 38%) aydın irəliləyiş; 2–3k datasetlə daha da yüksələcək.
  - `identity` (dəyişmədən): **33.3%** *(təsadüfi baza)*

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
