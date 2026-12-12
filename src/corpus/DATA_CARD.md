# AzSimple corpus v1 — data kartı

## Həcm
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

## Məhdudiyyətlər
- Xəbərlərin təxminən 22%-də dırnaqlı "Axar.az" qalır (cümlənin üzvüdür).
- Qanun hissəsi datasetin ilk 3000 sənədindən götürülüb, təsadüfi nümunə deyil.
- Bəzi qanun sənədlərində qeydiyyat damğası və imza xətləri var, bəzilərində PDF-dən qalan hərf aralığı pozuntuları ola bilər. Yalnız maliyyə hovuzunda pozuq mətn süzgəci tətbiq olunub.
- bank_maliyye "maliyyə hüququ"dur (qanun, Mərkəzi Bank qərarları, borc sazişləri). Kredit müqaviləsi və depozit şərtləri kimi müştəri sənədləri yoxdur.
- Bütün sənədlərdə src_level "umumi"dir. Uşaq və yeniyetmə səviyyəli mənbə mətni yoxdur.
- Ən uzun qanun sənədi 199 272 sözdür. Uzun sənədlər hissələrə bölünməyib.
- notes sahəsindəki cond=True yalnız "yalnız", "istisna olmaqla", "əgər" sözlərinə görədir (qanun və maliyyə üçün), xəbərdə hesablanmayıb.