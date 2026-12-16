# AzSimple corpus v1 — data kartı

## Həcm

|Domen|Sənəd|Cəmi söz|Median söz|
|-|-|-|-|
|xeber|4794|789 848|95|
|qanun|1188|1 971 752|545|
|bank\_maliyye|20|8 865|329|
|**Cəmi**|**6002**|**2 770 465**||

Söz sayı boşluqlara görə hesablanıb.

## Mənbələr və lisenziya

* xeber: LocalDoc/news\_azerbaijan (axar.az xəbərləri), cc-by-nc-4.0.
* qanun, bank\_maliyye: allmalab/eqanun (e-qanun.az), HF kartında apache-2.0.
* Dərsliklər (digital.edu.az) istifadə olunmayıb: istifadə şərtləri aydın deyil, "Bütün hüquqlar qorunur" qeydi var.
* Data və xam mətnlər git-ə yüklənmir, komanda daxilində paylaşılır.

## Necə hazırlanıb

* Xəbər: 5000 məqalə (stream, seed=42, buffer=2000) → boş və 30 sözdən qısa atıldı, "Axar.az xəbər verir ki," ifadəsi silindi, dırnaqsız "Axar.az" olan cümlələr atıldı → 4794.
* Qanun: datasetin ilk 3000 sənədi → başlıqda təyinat/təltif/azad etmə/dəyişiklik olanlar və 150 sözdən qısalar atıldı → 1208.
* bank\_maliyye: qanun içindən başlıqda bank/kredit/sığorta/valyuta/borc sözləri olan, 150-1500 söz arası 37 namizəd → əl ilə 20 seçildi.
* Format: JSONL (id, source, domain, src\_level, text, verified, notes).

## Məhdudiyyətlər

* Xəbərlərin təxminən 22%-də dırnaqlı "Axar.az" qalır (cümlənin üzvüdür).
* Qanun hissəsi datasetin ilk 3000 sənədindən götürülüb, təsadüfi nümunə deyil.
* Bəzi qanun sənədlərində qeydiyyat damğası və imza xətləri var, bəzilərində PDF-dən qalan hərf aralığı pozuntuları ola bilər. Yalnız maliyyə hovuzunda pozuq mətn süzgəci tətbiq olunub.
* bank\_maliyye "maliyyə hüququ"dur (qanun, Mərkəzi Bank qərarları, borc sazişləri). Kredit müqaviləsi və depozit şərtləri kimi müştəri sənədləri yoxdur.
* Bütün sənədlərdə src\_level "umumi"dir. Uşaq və yeniyetmə səviyyəli mənbə mətni yoxdur.
* \- Ən uzun qanun sənədi 199 272 sözdür. Hər sənəddən ən çoxu 5 hissə götürülüb, ona görə uzun sənədlərin mətni tam əhatə olunmayıb.
* notes sahəsindəki cond=True yalnız "yalnız", "istisna olmaqla", "əgər" sözlərinə görədir (qanun və maliyyə üçün), xəbərdə hesablanmayıb.

\## Sadələşdirmə üçün mənbə mətnləri (sources\_v2)

\- Qanun və maliyyə sənədləri sətir sərhədində təxminən 250 sözlük hissələrə bölündü (50-300 söz), imza/qeydiyyat izli 333 hissə atıldı: 1196 sənəddən 3462 hissə.

\- Hissənin id-si law\_X\_pN formatındadır. Train/test bölgüsü doc\_id-yə görə aparılmalıdır.

\- sources\_v1: 7719 mətn = 4257 xəbər (300 sözdən uzun 537 xəbər atıldı) + 3425 qanun hissəsi + 37 maliyyə hissəsi.

\- Benchmark sızmasının qarşısını almaq üçün 5 sözlük ardıcıllıqların ən azı 50%-i üst-üstə düşən sənədlər tam çıxarıldı: 50 benchmark mətnindən 4-ü tapıldı, 51 sənəd (173 mətn) silindi.

\- sources\_v2 (yekun): 7546 mətn.

