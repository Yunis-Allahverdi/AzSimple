# AzSimple corpus v1 — data kartı

## Həcm (corpus_v1)
| Domen | Sənəd | Cəmi söz | Median söz |
|---|---|---|---|
| xeber | 4794 | 789 848 | 95 |
| qanun | 1188 | 1 971 752 | 545 |
| bank_maliyye | 20 | 8 865 | 329 |
| **Cəmi** | **6002** | **2 770 465** | |

Söz sayı boşluqlara görə hesablanıb.

## Mənbələr və lisenziya
- xeber: LocalDoc/news_azerbaijan (axar.az xəbərləri), cc-by-nc-4.0.
- qanun, bank_maliyye: allmalab/eqanun (e-qanun.az), HF kartında apache-2.0.
- Dərsliklər (digital.edu.az) istifadə olunmayıb: istifadə şərtləri aydın deyil, "Bütün hüquqlar qorunur" qeydi var.
- Data və xam mətnlər git-ə yüklənmir, komanda daxilində paylaşılır.

## Necə hazırlanıb
- Xəbər: 5000 məqalə (stream, seed=42, buffer=2000) → boş və 30 sözdən qısa atıldı, "Axar.az xəbər verir ki," ifadəsi silindi, dırnaqsız "Axar.az" olan cümlələr atıldı → 4794.
- Qanun: datasetin ilk 3000 sənədi → başlıqda təyinat/təltif/azad etmə/dəyişiklik olanlar və 150 sözdən qısalar atıldı → 1208.
- bank_maliyye: qanun içindən başlıqda bank/kredit/sığorta/valyuta/borc sözləri olan, 150-1500 söz arası 37 namizəd → əl ilə 20 seçildi.
- Format: JSONL (id, source, domain, src_level, text, verified, notes).

## Sadələşdirmə üçün mənbə mətnləri (sources_v1 → sources_v2)
- sources_v1: 7719 mətn = 4257 xəbər + 3425 qanun hissəsi + 37 maliyyə hissəsi.
- Xəbər: yalnız 300 sözə qədər məqalələr saxlanıb (537 uzun məqalə, təxminən 11%, atılıb).
- Qanun və maliyyə sənədləri sətir sərhədində təxminən 250 sözlük hissələrə bölünüb (80 sözdən qısa quyruq, birləşəndə 300 sözü keçmirsə, əvvəlki hissəyə qatılıb). 50-300 sözlük hissələr saxlanıb.
- İmza/qeydiyyat izi olan 333 hissə atılıb.
- Hər sənəddən ən çoxu 5 hissə götürülüb (sənəd id-sinə bağlı sabit təsadüfi seçim). Hissənin id formatı law_X_pN-dir, doc_id sahəsi sənədi göstərir.
- Train/test bölgüsü doc_id-yə görə aparılmalıdır ki, eyni sənədin hissələri ayrı split-lərə düşməsin.
- Benchmark sızmasının qarşısını almaq üçün benchmark mətni ilə 5 sözlük ardıcıllıqları ən azı 50% üst-üstə düşən sənədlər tam çıxarılıb: 50 benchmark mətnindən 4-ü tapılıb, 51 sənəd (173 mətn) silinib.
- Yekun fayl: sources_v2.jsonl, 7546 mətn.

## Məhdudiyyətlər
- Xəbərlərin təxminən 22%-də dırnaqlı "Axar.az" qalır (cümlənin üzvüdür).
- Qanun hissəsi datasetin ilk 3000 sənədindən götürülüb, təsadüfi nümunə deyil.
- Bəzi qanun sənədlərində qeydiyyat damğası və imza xətləri var, bəzilərində PDF-dən qalan hərf aralığı pozuntuları ola bilər. Pozuq mətn süzgəci yalnız maliyyə hovuzunda tətbiq olunub.
- bank_maliyye "maliyyə hüququ"dur (qanun, Mərkəzi Bank qərarları, borc sazişləri). Kredit müqaviləsi və depozit şərtləri kimi müştəri sənədləri yoxdur.
- Bütün mənbə mətnlərində src_level "umumi"dir. Uşaq, yeniyetmə və ümumi səviyyələri sadələşdirilmiş çıxışa aiddir.
- Ən uzun qanun sənədi 199 272 sözdür. Hər sənəddən ən çoxu 5 hissə götürüldüyü üçün uzun sənədlər tam əhatə olunmayıb.
- Hissə sərhədi maddənin ortasına düşə bilər, hissə kontekstsiz oxuna bilər.
- 300 sözdən uzun xəbərlər sources fayllarında yoxdur.
- notes sahəsindəki cond=True yalnız "yalnız", "istisna olmaqla", "əgər" sözlərinə görədir (qanun və maliyyə üçün), xəbərdə hesablanmayıb.