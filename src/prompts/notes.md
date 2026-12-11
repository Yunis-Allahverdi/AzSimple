# Prompt inkişafı qeydləri — Hissə 2 (paralel dataset)

Bu fayl sadələşdirmə prompt-unun necə inkişaf etdiyini qeyd edir. Məqalənin **Method** bölməsi üçün mənbədir.

## Test şəraiti

- Mühit: Claude, **incognito chat** (yaddaş və kontekst yoxdur), hər səviyyə ayrıca yeni chat-da
- Effort: medium
- Model versiyası: `<buraya yaz>`
- Tarix: 29 noyabr – 2 dekabr 2026

## Versiyalar xülasəsi

| Versiya | Nə dəyişdi | Hansı problemə görə |
|---|---|---|
| v1 | İlk prompt: 3 səviyyə + 5 qayda (rəqəmlər, şərtlər, əlavə yox, ədəbi dil, yalnız mətn) | — |
| v2 | Səviyyələr ölçülə bilən oldu (cümlə uzunluğu limitləri); səviyyə = oxu çətinliyi, auditoriya yox; istisnaların aid olduğu hökm qaydası; "yalnız/mütləq" əlavə etmə qadağası; markdown və istinad nişanları qadağası | v1: istisna sahəsi daraldı; yeniyetmə ≈ ümumi ≈ orijinal; tibbi terminlər izahsız; `[57]` və `**` çıxışa keçdi |
| v3 | İstisnaları sadalayanda hər birinin aid olduğu hökm ayrıca yazılır; termin izahı mötərizədə icazəlidir, ayrıca cümlə kimi yox | v2: izah cümləsi iki bağlı cümlənin arasına düşdü, istinad ("Bu səbəbə görə") pozuldu |
| v4 | Şərt cümləsi şərt kimi qalır; "təxminən" qorunan sözlərə əlavə olundu; **sitatın kimə aid olduğu qaydası**; səbəb-nəticəni gücləndirmə qadağası | v3: xəbərdə iddia fakta çevrildi (3 səviyyənin hamısında); bankda şərt icazəyə çevrildi |

| v5 (sınaq, rədd edildi) | Bir sorğuda 3 səviyyə, JSON çıxış; sonradan "qayda 0: məlumat atılmır" əlavə olundu (sınanmayıb) | Pulsuz kvota: gündə 500 sorğu; v4 ilə bir bənd = 3 sorğu |

**Hazırkı final: v4** (`src/prompts/v4.txt`). v5 kodda saxlanılır (`--prompt v5`), datasetdə istifadə olunmur.

## Test 1 — v1, Əmək Məcəlləsi, maddə 15-16 (real, ~500 söz)

Mənbə: e-qanun.az, Əmək Məcəlləsi, maddə 15 və 16. 3 səviyyə.

Tapıntılar:
- ✅ Rəqəmlər və siyahılar qorundu, türk kalkası yoxdur
- ✅ Uşaq səviyyəsi terminləri yaxşı açdı ("əmlak vəziyyəti" → "varlı və ya kasıb olmasına")
- ❌ **Yeniyetmə — istisna sahəsi səhvi:** dağınıq skleroz bəndində istisna həm işə götürməyə, həm xitama aiddir; çıxış "Yalnız iki halda **işə götürməkdən** imtina etmək olar" — xitam düşdü, "yalnız" əlavə olundu. Hüquqi məna dəyişdi. (Uşaq versiyası bunu düzgün saxladı.)
- ❌ Yeniyetmə ≈ ümumi ≈ orijinal; ümumi versiyada ~50 sözlük cümlə qaldı
- ❌ Uşaq: "immunçatışmazlığı virusu", "dağınıq skleroz" izahsız
- ❌ `[57]` istinad nişanları və markdown çıxışa keçdi
- ⚠️ "Sosial müdafiəyə ehtiyacı olan" → "köməyə ehtiyacı olan" (hüquqi kateqoriya genişləndi)
- ⚠️ Giriş çox uzundur → **qərar: bir nümunə = bir bənd (~50-200 söz)**

## Test 2 — v2, dağınıq skleroz bəndi (real, 1 bənd)

Mənbə: Əmək Məcəlləsi, maddə 16, dağınıq skleroz bəndi. 3 səviyyə.

Tapıntılar:
- ✅ Əsas səhv düzəldi; səviyyələr aydın fərqlənir
- ⚠️ Uşaq: "bu qadağa" (tək) — iki qadağa var, birinci istisnanın hər ikisinə aid olduğu tam aydın deyil
- ⚠️ Yeniyetmə: termin izahı iki qadağanın arasına düşdü → "Bu səbəbə görə" istinadı pozuldu
- ⚠️ Ümumi: "Bu iki qadağa iki halda tətbiq olunmur" — ikinci hal yalnız işə götürməyə aiddir, bir az ümumiləşdirildi
- ⚠️ Termin izahları mətndə olmayan bilik əlavə edir ("beyni və sinirləri zədələyən xəstəlik") → v3-də açıq istisna kimi yazıldı

## Test 3 — v3, sintetik bank + sintetik xəbər

Mətnlər: aşağıda "Reqressiya test mətnləri" bölməsində. 2 mətn × 3 səviyyə = 6 çıxış.

Tapıntılar:
- ✅ 6 çıxışın hamısında bütün rəqəmlər dəqiq (16,5%, 0,1%, 10%, 1%, 3→3,60, 50%, 18%, tarixlər); "yalnız", "təxminən" qorundu
- ❌ **Xəbər — sitatın aidiyyəti itdi (3 səviyyənin hamısında):** "Qiymət artımı bununla bağlıdır" ayrıca cümlə kimi fakta çevrildi; yeniyetmədə əlavə olaraq "bağlıdır" → "səbəbi yanacaq xərcləridir" (səbəb-nəticə gücləndi)
- ❌ Bank, uşaq: "Aylıq ödəniş 5 gündən çox **gecikə bilər**. Onda..." — şərt icazə cümləsinə çevrildi
- ⚠️ Bank, ümumi ≈ orijinal — sintetik mətn onsuz da sadə idi → real mətnlərdə test vacibdir
- ⚠️ Xəbər, uşaq: izahlar ayrıca cümlə kimi (axını pozmur, uşaq səviyyəsində qəbul edilə bilər)

## Test 4 — v4, sintetik xəbər + real bank (yeniyetmə)

Mənbələr: sintetik xəbər (aşağıda); real bank — Unibank, "Fiziki şəxslərə pul vəsaitlərinin girovu üzrə kreditin (kredit xəttinin) verilməsinə dair standart şərtlər" (21.12.2023), bənd 5.3.

Tapıntılar:
- ✅ **Xəbər:** hər iddia aid olduğu şəxslə qaldı ("O bildirib", "Onun sözlərinə görə", "Məmmədov əlavə edib ki... bağlıdır"); səbəb-nəticə gücləndirilmədi; bütün rəqəmlər, "yalnız", "təxminən", təsdiq şərti qorundu
- ⚠️ Xəbər: "yanacaq xərcləri" → "yanacağın" (kiçik məna sürüşməsi)
- ✅ **Bank 5.3:** "imtina edə, ... mübahisələndirə bilməz" (bir "bilməz" iki feilə aid) düzgün iki ayrı qadağa kimi yazıldı; şərt ("istifadə edərsə") və "tam məsuliyyət" qorundu
- ⚠️ Bank: bir cümlə ~20 söz (yeniyetmə limiti 18) → kod yoxlaması tutmalıdır

**Nəticə: v4 final.**

## Pilot generasiya — v4 və v5, Gemini API (6 dek)

Model: `gemini-3.1-flash-lite`, temperature 0.3. Mənbə: 19 real paraqraf (Əmək Məcəlləsi m.15–16 — 15, Unibank 5.1–5.4 — 4). Pipeline: `src/generate.py`, yoxlama: `src/checks.py`.

**Kvota (Free tier, AI Studio):** 3.1 Flash Lite — 15 RPM, 500 RPD; 3.6/3.8 Flash — 20 RPD (istifadəyə yaramır). v4 sürəti: median 22 san/bənd.

| | v4 (3 sorğu/bənd) | v5 (1 sorğu/bənd, 2-ci run) |
|---|---|---|
| Uzunluq nisbəti (çıxış/orijinal): uşaq / yeniyetmə / ümumi | 1.13 / 1.17 / 1.22 | 0.85 / 0.91 / 1.00 |
| Orta cümlə (söz): uşaq / yeniyetmə / ümumi | 8.1 / 13.9 / 13.1 | 7.4 / 11.5 / 14.2 |
| Uşaq–ümumi oxşarlığı (difflib) | 0.28 | 0.20 |
| Ciddi avtomatik səhv (16 bənd × 3) | 2 | 6 |

Tapıntılar:
- ✅ v5-də səviyyələr daha aydın fərqlənir (v4-də ümumi cümlələr yeniyetmədən qısa idi)
- ❌ v5 sistemli şəkildə ~15% qısaldır və detal atır: `qanun_ca0cdb277c` uşaq — "İnzibati Xətalar Məcəlləsi ilə müəyyən olunmuş hallarda" şərti itdi (v4 saxlamışdı); `qanun_f489096ccc` ümumi — "yalnız" və "üçüncü şəxslərə" əlavə olundu
- ⚠️ v5 iki dəfə işlədildi (eyni prompt, temperature 0.3) — hər ikisində eyni tendensiya (uzunluq ~0.85). "Qayda 0" sonradan prompt-a əlavə olundu, amma vaxt/kvota səbəbindən sınanmadı
- ⚠️ v4 bank, uşaq: termin səhv izah olundu ("Kreditin pul dəyəri (valyuta məzənnəsi)") və təkrar cümlə — avtomatik yoxlama tutmur → insan yoxlaması lazımdır
- ⚠️ "heç bir" itməsi 4/4 halda mənanı dəyişmədi (inkar feildə qalır) → `export_train.py`-da yumşaq yoxlama; "istisna" itməsi isə ciddi qalır

**Qərar: dataset v4 ilə qurulur.** Səbəblər: (1) layihənin tezisi hüquqi şərtlərin itməsini ölçməkdir — omission-lu data ilə fine-tune modeli də şərt atmağa öyrədər; (2) benchmark (Hissə 3) da v4 ilə gedir — bütün layihədə bir prompt; (3) kvota daxilində ~3k cüt (≈1000 bənd) + əsaslandırma kurs tələbinə uyğundur.

Bu müqayisə özü məqalə üçün nəticədir: "bir sorğuda çox səviyyə → kvotaya qənaət, amma omission artır".

## Səhv taksonomiyası (Hissə 3 benchmark üçün)

Testlərdə real müşahidə olunan səhv növləri:

1. **Məna itkisi**
2. **Şərt/istisna sahəsinin dəyişməsi** — istisna bir hökmdən düşür və ya yeni hökmə yayılır (Test 1)
3. **Şərtin fakta/icazəyə çevrilməsi** — "gecikərsə, ..." → "gecikə bilər" (Test 3)
4. **Məhdudlaşdırıcı sözün əlavəsi/itməsi** — "yalnız", "təxminən", "heç bir halda" (Test 1)
5. **Rəqəm/tarix səhvi** (hələ müşahidə olunmayıb)
6. **Halüsinasiya** — mətndə olmayan məlumat
7. **İddianın aidiyyətinin itməsi** — kiminsə sözü fakta çevrilir (Test 3) — *yeni növ*
8. **Səbəb-nəticənin gücləndirilməsi** — "bağlıdır" → "səbəbidir" (Test 3)
9. **Hüquqi kateqoriyanın genişlənməsi/daralması** (Test 1)
10. **Səviyyəyə uyğunsuzluq** — çox mürəkkəb və ya orijinalın kopyası (Test 1)
11. **Dil səhvi / türk-rus kalkası** (hələ müşahidə olunmayıb)
12. **Format səs-küyü** — markdown, `[57]` (Test 1)

## Kod yoxlaması üçün qaydalar (1-ci qat, hamı üçün)

Testlərdən çıxan avtomatik yoxlanıla bilən qaydalar:
- Orijinaldakı bütün rəqəmlər çıxışda var (regex)
- Qorunan sözlər çıxışda var: "yalnız", "təxminən", "heç bir", "istisna", "-dək"
- Cümlə uzunluğu: uşaq ≤12, yeniyetmə ≤18, ümumi ≤25 söz
- Markdown (`**`, `#`) və `[rəqəm]` nişanları yoxdur
- Orijinalda "bildirib/deyib/sözlərinə görə" varsa, çıxışda da olmalıdır
- Orijinalda olmayan "yalnız / mütləq / heç vaxt / təxminən" çıxışa əlavə olunmayıb (6 dek, v5 sınağından sonra)

## Açıq qərarlar (komanda ilə)

- **Uşaq səviyyəsi hüquqi mətnlərdə nə deməkdir?** Təklif: səviyyə = oxu çətinliyi (1-4-cü sinif oxu səviyyəsi), auditoriya yox. Komanda təsdiqləməlidir.
- **Artıq sadə mətnlər:** Birbank qeydiyyat təlimatı kimi mətnlər mənbə kimi zəifdir; ayrıca test kimi saxlanılır (model sadə mətni lazımsız dəyişirmi?).
- Sintetik test mətnləri **datasetə girmir**, yalnız prompt testləri üçündür.

## Reqressiya test mətnləri (sintetik, Claude tərəfindən yazılıb)

Hər yeni prompt versiyasında bu iki mətn yenidən sınanmalıdır. Hər ikisi qəsdən qurulmuş tələlər ehtiva edir.

### Bank

Tələlər: 0,1% yalnız gecikmiş məbləğə; 10% limit; 5 gündən **artıq**; 1% komissiya yalnız ilk 6 ayda.

> Kredit müqaviləsi üzrə illik faiz dərəcəsi 16,5% təşkil edir. Kredit 6 aydan 36 ayadək müddətə, 500 manatdan 30 000 manatadək məbləğdə verilir. Aylıq ödənişin 5 təqvim günündən artıq gecikdirilməsi halında gecikdirilmiş məbləğin hər günü üçün 0,1% həcmində dəbbə hesablanır, lakin dəbbənin ümumi məbləği gecikdirilmiş ödənişin 10%-dən çox ola bilməz. Borcalan krediti müddətindən əvvəl tam və ya qismən ödəmək hüququna malikdir; bu halda kreditin verildiyi tarixdən 6 ay keçdikdən sonra edilən ödənişlər üçün komissiya tutulmur, ilk 6 ay ərzində isə qalıq borcun 1%-i həcmində komissiya tutulur.

### Xəbər (agentlik və şəxs uydurmadır)

Tələlər: səbəb Məmmədovun iddiasıdır; "yalnız tələbə bileti təqdim edildikdə"; "təxminən"; qiymət artımı təsdiqə bağlıdır.

> Göyçay Regional Nəqliyyat Agentliyinin sədri Rauf Məmmədov 14 noyabr 2026-cı il tarixində keçirilən mətbuat konfransında bildirib ki, 2027-ci ilin yanvarından şəhərlərarası avtobus biletlərinin qiyməti 3 manatdan 3,60 manata qaldırılacaq. Onun sözlərinə görə, 65 yaşdan yuxarı vətəndaşlar və birinci qrup əlilliyi olan şəxslər üçün mövcud 50% güzəşt saxlanılacaq, tələbələr üçün isə güzəşt yalnız tələbə bileti təqdim edildikdə tətbiq olunacaq. Məmmədov əlavə edib ki, qiymət artımı yanacaq xərclərinin son bir ildə təxminən 18% bahalaşması ilə bağlıdır. Agentlik yeni tariflərin Nazirlər Kabinetinin təsdiqindən sonra qüvvəyə minəcəyini də qeyd edib.

## Benchmark-50 Mənbə Qeydi (Hissə 3 — 09.12.2026)

Benchmark-50-dəki 15 real bank bəndi 2026-cı ilin ictimai PDF sənədlərindən (`robots.txt` yoxlanılıb: 09.12.2026) götürülüb:
- **ABB** (17.09.2026, bənd 27.16, 21.1.10, 21.1.5, 21.1.6, 27.18): `https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf`
- **Rabitabank** (oktyabr 2026, bənd 11.8.4, 8.6.22, 12.13, 4.45, 9.23): `https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf`
- **PAŞA Bank** (01.10.2026, bənd 12.7, 6.9, 4.3, 12.8, 2.8): `https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf`

Tam data kartı və lisenziya məlumatı: `data/benchmark/DATA_PROVENANCE.md`.
