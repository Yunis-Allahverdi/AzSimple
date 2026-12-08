# AzSimple — Ədəbiyyat İcmalı (Hissə 4, Həftə 1)

Bu sənəd Azərbaycanca neyron mətn sadələşdirmə (AzSimple) layihəsinin elmi əsasını qurmaq üçün 4 əsas istiqamətdə 14 məqalə və seminar icmalını əhatə edir: (1) TSAR / READIxTSAR və səviyyə nəzarəti, (2) qiymətləndirmə metrikləri və idarə olunan sadələşdirmə, (3) çoxdilli / az resurslu sadələşdirmə, LLM benchmark-ları və QLoRA, (4) SIGTURK və türk dillərində (o cümlədən Azərbaycan dilində) tədqiqatlar.

---

## 1. TSAR və READIxTSAR — Səviyyə nəzarətli sadələşdirmə

### 1. Saggion et al. (2022) — *Findings of the TSAR-2022 Shared Task on Multilingual Lexical Simplification* (TSAR @ EMNLP 2022)
İngilis, ispan və portuqal dilləri üzrə çoxdilli leksik sadələşdirmə yarışmasının (14 komanda) nəticələrini ümumiləşdirir. Kəmiyyət nəticələri göstərir ki, modellər ingilis dilində digər dillərlə müqayisədə xeyli yüksək nəticə verir və dillərarası keyfiyyət fərqi böyükdür. AzSimple üçün vacib dərs: çoxdilli modellərin performansı resurs səviyyəsindən güclü asılıdır, buna görə Azərbaycan dili üçün ayrıca benchmark qurulması zəruridir.

### 2. Alva-Manchego et al. (2025) — *Findings of the TSAR 2025 Shared Task on Readability-Controlled Text Simplification* (TSAR @ EMNLP 2025)
B2+ səviyyəli mətnlərin hədəf CEFR səviyyələrinə (A1, A2, B1) sadələşdirilməsi üzrə ilk ortaq tapşırığı (20 komanda, 48 sistem) analiz edir. İştirakçıların əksəriyyəti LLM-lərdən (iterativ təkmilləşdirmə, prompt optimallaşdırması və LLM-as-a-judge yoxlamaları) istifadə etmiş, qiymətləndirmə isə semantik oxşarlıq + hədəf səviyyə dəqiqliyinin birləşməsi ilə aparılmışdır. Bu yanaşma AzSimple-ın 3 səviyyəli (uşaq / yeniyetmə / ümumi) quruluşu və səviyyə klassifikatoru ilə birbaşa üst-üstə düşür.

### 3. READIxTSAR Workshop (2026) — *Joint Workshop on Readability and Text Simplification* (LREC 2026)
Oxunaqlılıq (READI) və mətn sadələşdirmə (TSAR) icmalarını birləşdirən 2026-cı il seminarında ənənəvi oxunaqlılıq göstəricilərinin müasir avtomatik metriklər və insan qiymətləndirməsi ilə əlaqəsi araşdırılır. Tədqiqatlar göstərir ki, yalnız oxunaqlılıq ballarına baxmaq semantik itkiləri gizlədə bilər; eyni zamanda Qwen kimi açıq modellərin təlimatla (instruction-tuning) sadələşdirməyə uyğunlaşdırılması aktual istiqamətdir. AzSimple bu səbəbdən oxunaqlılığı ayrıca məhsul kimi yox, məna qorunması və insan yoxlaması ilə birlikdə tətbiq edir.

---

## 2. Qiymətləndirmə metrikləri və idarə olunan sadələşdirmə

### 4. Xu et al. (2016) — *Optimizing Statistical Machine Translation for Text Simplification* (TACL 2016)
Mətn sadələşdirmədə standart qiymətləndirmə metriki olan **SARI**-ni təqdim edir. SARI modelin etdiyi əməliyyatları üç hissədə ölçür: orijinaldan saxlanılan (`keep`), yeni əlavə olunan (`add`) və silinən (`delete`) n-qramların istinadla uyğunluğu. AzSimple-ın `src/eval/metrics.py` skriptində həm ümumi SARI, həm də bu üç komponent ayrıca izlənilir.

### 5. Alva-Manchego et al. (2019) — *EASSE: Easier Automatic Sentence Simplification Evaluation* (EMNLP-IJCNLP 2019)
Mətn sadələşdirmə tədqiqatlarında fərqli tokenləşdirmə və metrik hesablama uyğunsuzluqlarını aradan qaldırmaq üçün standart qiymətləndirmə paketi (EASSE) təqdim edir. SARI, BLEU, FKGL və sıxılma nisbəti kimi metriklərin vahid protokol altında hesablanmasının vacibliyini göstərir. AzSimple-da bütün komandanın (Hissə 3 və Hissə 5) vahid `src/eval/` skriptini işlətməsi məhz bu təkrarlanabilirlik prinsipinə əsaslanır.

### 6. Zhang et al. (2020) — *BERTScore: Evaluating Text Generation with BERT* (ICLR 2020)
Səthi n-qram üst-üstə düşməsi əvəzinə kontekstual transformer vektorları üzərindən semantik oxşarlığı ölçən **BERTScore** (Precision, Recall, F1) metrikini təklif edir. Sadələşdirmə zamanı sözlər sinonimlərlə əvəz olunduğu üçün SARI-nin qaçıra biləcəyi məna qorunmasını ölçməkdə faydalıdır. AzSimple-da çoxdilli `xlm-roberta-base` / `mBERT` əsaslı BERTScore həm istinada, həm də orijinal mətnə qarşı hesablanır.

### 7. Martin et al. (2020) — *Controllable Sentence Simplification (ACCESS)* (LREC 2020)
Sadələşdirmə modelinin girişinə xüsusi idarəetmə tokenləri (uzunluq nisbəti, leksik mürəkkəblik, sintaktik dərinlik) əlavə etməklə çıxışın sadəlik dərəcəsinə nəzarət etməyi göstərir. Modelin eyni mətni fərqli hədəf auditoriyalar üçün fərqli səviyyələrdə sadələşdirə bildiyini sübut edir. AzSimple-da bu ideya LLM prompt-unda və QLoRA təlimində açıq səviyyə etiketi (`uşaq` / `yeniyetmə` / `ümumi`) şəklində tətbiq olunur.

### 8. Martin et al. (2022) — *MUSS: Multilingual Unsupervised Sentence Simplification by Mining Paraphrases* (ACL 2022)
Paralel sadələşdirmə korpusu olmayan dillərdə böyük mətnlərdən semantik oxşar cümlə cütləri (parafrazlar) çıxararaq çoxdilli sadələşdirmə modelləri öyrədir. Paralel datanın olmadığı şəraitdə avtomatik korpus qurmağın mümkünlüyünü göstərsə də, bu yanaşma böyük monolingual korpus və mürəkkəb mədənçilik (mining) pipeline-ı tələb edir. AzSimple daha az resurslu Azərbaycan dili üçün LLM əsaslı paralel generasiya + insan yoxlaması yolunu seçir.

---

## 3. LLM Benchmark-ları, çoxdilli/az resurslu data və QLoRA

### 9. Kew et al. (2023) — *BLESS: Benchmarking Large Language Models on Sentence Simplification* (EMNLP 2023)
44 fərqli LLM-i (ölçü, arxitektura və açıq/qapalı statusuna görə) Vikipediya, xəbər və tibb domenlərində few-shot sadələşdirmə üzrə sistemli müqayisə edir. Göstərir ki, iri LLM-lər xüsusi təlim olmadan da klassik modellərlə rəqabət aparır, lakin səhv növləri (məlumat itkisi, halüsinasiya) domenə görə dəyişir. AzSimple-ın Hissə 3 benchmark-ı bu yanaşmanı ilk dəfə Azərbaycan dilinə və hüquq/bank/xəbər domenlərinə tətbiq edir.

### 10. Ryan, Naous & Xu (2023) — *Revisiting non-English Text Simplification: A Unified Multilingual Benchmark (MultiSim)* (ACL 2023)
İngilis dilindən kənar sadələşdirmə resurslarını birləşdirərək 12 dildə 27 mənbədən ibarət 1.7M+ cütlük **MultiSim** benchmark-ını təqdim edir. Çoxdilli fine-tuning (mT5) və iri açıq modellərlə (BLOOM-176B) few-shot sadələşdirmənin imkanlarını araşdırır; lakin 12 dil arasında nə Azərbaycan dili, nə də hər hansı türk dili yer almır. Bu boşluq AzSimple-ın elmi aktuallığını birbaşa əsaslandırır.

### 11. Dettmers et al. (2023) — *QLoRA: Efficient Finetuning of Quantized LLMs* (NeurIPS 2023)
Əsas modeli 4-bit NormalFloat (NF4) formatında kvantlaşdırıb yalnız aşağı ranqlı LoRA adapterlərini öyrətməklə 16-bit fine-tuning keyfiyyətinə yaxın nəticə əldə etməyi göstərir. Yaddaş tələbini kəskin azaltdığı üçün məhdud GPU yaddaşında lokal modellərin öyrədilməsini mümkün edir. AzSimple-da 10GB MIG GPU limiti daxilində 1–3B açıq modelin öyrədilməsi (Hissə 5) birbaşa QLoRA metoduna söykənir.

---

## 4. SIGTURK, türk dillərində sadələşdirmə və Azərbaycan dili

### 12. Bektaş, Dinç & Eryiğit (2024) — *LLMs for Document-Level Text Simplification in Turkish* (UBMK / IEEE 2024)
Türk dilində xarici dil öyrənənlər üçün (CEFR A1, A2, B1) sənəd səviyyəsində mətn sadələşdirmədə ChatGPT-4o modelinin zero-shot imkanlarını araşdırır. Prompt-a dil səviyyəsinə uyğun qrammatika və lüğət qaydaları əlavə olunur, nəticələr isə paralel insan korpusu üzərində BLEU, SARI, D-SARI və BERTScore ilə ölçülür. Türk dillərində LLM əsaslı səviyyəli sadələşdirmə üzrə AzSimple-a ən yaxın istinad işidir; fərq olaraq AzSimple hüquq/bank mətnlərinə, "qırmızı xətt" şərt/rəqəm qorunmasına və lokal QLoRA distillasiyasına fokuslanır.

### 13. Automatic Lexical Simplification for Turkish (arXiv:2201.05878, 2022)
Türk dilində mətn sadələşdirmə resurslarının kəskin çatışmazlığını vurğulayaraq leksik sadələşdirmə problemini tədqiq edir. İltisaqi (aqlütinativ) və morfoloji cəhətdən zəngin dillərdə şəkilçi strukturu və kök dəyişikliklərinin ingilis dili üçün qurulmuş sadə pipeline-ları yararsız etdiyini göstərir. Eyni morfoloji xüsusiyyətlər Azərbaycan dilinə də xasdır — bu, AzSimple-da xüsusi AZ oxunaqlılıq göstəricilərinin (heca = sait sayı) və qayda yoxlamalarının (`-dək`, `İ`/`I` normallaşdırması) vacibliyini izah edir.

### 14. SIGTURK Workshop Series (ACL 2024; EACL 2026) və *Open Foundation Models for Azerbaijani Language* (2024)
ACL 2024-də ilk dəfə keçirilən və EACL 2026-da davam etdirilən **SIGTURK** seminarı türk dilləri üçün NLP benchmark-ları, korpuslar və modellərin inkişafını bir araya gətirir; paralel olaraq 2024-cü ildə Azərbaycan dili üçün `DOLLMA` korpusu və `aLLMA` açıq modelləri təqdim olunmuşdur. Buna baxmayaraq, nə SIGTURK materiallarında, nə də mövcud Azərbaycan dili korpuslarında paralel mətn sadələşdirmə dataseti və ya rəsmi/hüquqi mətnlərdə LLM səhv benchmark-ı mövcuddur. AzSimple bu boşluğu dolduraraq gələcək TSAR və ya SIGTURK (2027) məqaləsi üçün birbaşa baza yaradır.

---

## Qısa nəticə: Tədqiqat boşluğu (Research Gap)

| İstiqamət | Mövcud vəziyyət | AzSimple-ın töhfəsi |
|---|---|---|
| **Çoxdilli TS benchmark-ları** | MultiSim (12 dil) və TSAR əsasən Avropa/Asiya böyük dillərini əhatə edir; Azərbaycan dili yoxdur. | İlk Azərbaycanca paralel sadələşdirmə dataseti + 3 səviyyəli (uşaq/yeniyetmə/ümumi) təriflər. |
| **LLM etibarlılığı (hüquq/bank)** | BLESS və TSAR 2025 LLM-lərin güclü olduğunu göstərir, amma rəsmi AZ mətnlərində rəqəm/şərt itkiləri ölçülməyib. | Sistemli səhv taksonomiyası + avtomatik qayda yoxlaması + SARI/BERTScore benchmark-ı. |
| **Məxfi sənədlər üçün lokal model** | İri kommersiya API-ləri məxfi sənədlər üçün uyğun deyil. | 10GB GPU-da QLoRA ilə öyrədilmiş 1–3B lokal model və "GPT-nin neçə faizi?" müqayisəsi. |
