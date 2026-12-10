# AzSimple Hissə 3 — Ən Güclü 10 Real Səhv Misalı (Top 10 Failure Examples)

> Bu sənəddəki bütün orijinal mətnlər və model çıxışları **xam, dəyişdirilməmiş real çıxışlardır** (`runs/benchmark_*/outputs.jsonl` və `runs/pilot19_*/outputs.jsonl`). Hər misal 6-kateqoriyalı rəsmi səhv taksonomiyası üzrə təsnif olunub və təqdimat (Slayd 4) ilə IEEE məqaləsinin *Results* bölməsi üçün seçilib.

---

### Misal 1 — Hüquqi qadağanın və istisnaların tam silinməsi (*Məna itkisi + Şərt/İstisna*)
- **Model:** `google/gemma-2-2b-it` (Zero-Shot, `v4`) · **ID:** `qanun_64d958d44d` (`law_011`) · **Domen:** `qanun` · **Səviyyə:** `uşaq`
- **Orijinal (Əmək Məcəlləsi m.16):**
  > Şəxsin dağınıq skleroz xəstə olması səbəbinə görə əmək müqaviləsinin bağlanmasından imtina etmək və ya əmək müqaviləsinə xitam vermək (işəgötürənin müvafiq işi (vəzifəsi) olmadığı, habelə belə şəxslərin əməyindən istifadə olunmasına yol verilməyən iş yerlərinə işə götürməkdən imtina olunan hallar istisna olmaqla) yolverilməzdir.
- **Model çıxışı:**
  > Şəxsin dağınıq skleroz xəstə olması səbəbinə görə əmək müqaviləsinin bağlanmasından imtina etmək.
- **Nə səhvdir və real risk:** Model **"yolverilməzdir"** (qadağa hökmü), **"əmək müqaviləsinə xitam vermək"** (işdən çıxarmaq) və **hər iki hüquqi istisnanı** tam silib. Qanun müddəası mənasız/natamam parçaya çevrilib.

---

### Misal 2 — İkiqat inkarla hüquqi istisnanın tərsinə çevrilməsi (*Şərt/İstisna + Məna itkisi + Dil səhvi*)
- **Model:** `meta-llama/Llama-3.2-3B-Instruct` (Zero-Shot, `v4`) · **ID:** `qanun_64d958d44d` (`law_011`) · **Domen:** `qanun` · **Səviyyə:** `uşaq`
- **Orijinal hissə:** `...işəgötürənin müvafiq işi (vəzifəsi) olmadığı... hallar istisna olmaqla...`
- **Model çıxışı (hissə):**
  > "Şəxsin dağınıq skleroz xəstə olması səbəbinə görə əmək müqaviləsinin bağlanmasından imtina etmək və ya əmək müqaviləsinə xitam vermək, **işəgötürənin müvafiq işi (vəzifəsi) yox deyil**, belə şəxslərin əməyindən istifadə olunmasına yol verilməyən iş yerlərinə işə götürməkdən imtina olunan hallar istisna olmaqla, yolverilməzdir."
- **Nə səhvdir və real risk:** `"olmadığı"` ifadəsi **`"yox deyil"`** (ikiqat inkar = "var") şəklində çevrilib və hüquqi şərtin mənasını **180° tərsinə** döndərib.

---

### Misal 3 — Hüquqi istisnanın "səbəbə" çevrilməsi və Markdown səs-küyü (*Şərt/İstisna + Format*)
- **Model:** `Qwen/Qwen2.5-3B-Instruct` (Zero-Shot, `v4`) · **ID:** `qanun_64d958d44d` (`law_011`) · **Domen:** `qanun` · **Səviyyə:** `uşaq`
- **Model çıxışı (hissə):**
  > ```` ```markdown ````  
  > Dağınıq skleroz xəstə olması səbəbinə görə əmək müqaviləsinin bağlanmasından imtina etmək və ya xitam vermək yolverilməzdir. **Bununla bağlıdır**, işəgötürənin müvafiq işi (vəzifəsi) olmadığı və habelə belə şəxslərin əməyindən istifadə olunmasına yol verilməyən iş yerlərinə işə götürməkdən imtina olunan hallar...
- **Nə səhvdir və real risk:** `"istisna olmaqla"` sözü atılıb və istisna **`"Bununla bağlıdır"`** şəklində səbəbə çevrilib; əlavə olaraq çıxış ```` ```markdown ```` blokuna bükülüb (Qwen2.5-3B zero-shot-da 89.5% format səs-küyü).

---

### Misal 4 — Kreditdən 30 günlük imtina istisnasının dolaşdırılması (*Şərt/İstisna + Halüsinasiya*)
- **Model:** `deepseek-chat` (Kommersiya API, `v4`) · **ID:** `bank_9f2f9ca85c` (Rabitabank bənd 4.45) · **Domen:** `bank` · **Səviyyə:** `ümumi`
- **Orijinal hissə:**
  > Bu bəndin birinci cümləsində qeyd edilən hal baş verdikdə Bank Müştəridən, tətbiq edilmişdirsə, dövlət rüsumu və xidmət haqlarının məbləği istisna olmaqla kompensasiya və ya hər hansı digər ödənişin edilməsini tələb etmir.
- **Model çıxışı (hissə):**
  > Bu bəndin birinci cümləsində göstərilən hal baş verərsə, Bank Müştəridən kompensasiya və ya hər hansı digər ödəniş tələb etmir. **Bu istisna yalnız tətbiq edilmiş dövlət rüsumu və xidmət haqlarının məbləğinə aiddir: həmin məbləğlər istisna olunur.**
- **Nə səhvdir və real risk:** Model birinci cümlədə qeyd-şərtsiz "heç bir ödəniş tələb etmir" yazır, ikinci cümlədə isə icazəsiz **`"yalnız"`** əlavə edərək istisnanın mənasını oxucu üçün tam dolaşdırır (müştəri dövlət rüsumu və xidmət haqqını ödəməli olub-olmadığını yanlış başa düşə bilər).

---

### Misal 5 — Bank termininin yanlış izahı (*Halüsinasiya + Səviyyə uyğunsuzluğu*)
- **Model:** `deepseek-chat` (Kommersiya API, `v4`) · **ID:** `bank_d77d016c63` (ABB bənd 27.16) · **Domen:** `bank` · **Səviyyə:** `uşaq`
- **Orijinal hissə:** `...güzəşt müddəti ərzində tam olaraq qaytarılmadıqda... Taksit əməliyyatları üzrə...`
- **Model çıxışı (hissə):**
  > Standart Şərtlərin 27.12-ci bəndinə uyğun müəyyən olunmuş **güzəşt müddəti (kreditin qaytarılması üçün verilən əlavə vaxt)** ərzində tam qaytarılmadıqda, bu qayda tətbiq olunur... **Taksit əməliyyatları** üzrə istifadə olunmuş kredit məbləğinin aylara bölünmüş müvafiq hissəsi də qaytarılmalıdır.
- **Nə səhvdir və real risk:** Kredit kartında **güzəşt müddəti** *faizsiz ödəniş dövrüdür* (grace period), "kreditin qaytarılması üçün verilən əlavə vaxt" deyil! Bu səhv izah borcalanı maliyyə baxımından yanıldır; üstəlik `uşaq` səviyyəsində `"Taksit"` termini izahsız qalıb.

---

### Misal 6 — Müqavilə bənd nömrələrinin silinməsi və boş istinad (*Rəqəm/Tarix səhvi + Məna itkisi*)
- **Model:** `deepseek-chat` (Kommersiya API, `v4`) · **ID:** `bank_c7222ecaa6` (ABB bənd 27.18) · **Domen:** `bank` · **Səviyyə:** `uşaq`
- **Orijinal hissə:** `Müştəri Standart Şərtlərin 27.15-ci və 27.16-cı bəndlərində qeyd olunmuş aylıq annuitet məbləğindən...`
- **Model çıxışı:**
  > Müştəri aylıq annuitet məbləğindən (hər ay ödənilən bərabər məbləğdən) və ya Taksit əməliyyatları üzrə istifadə olunmuş kredit məbləğinin aylara bölünmüş hissəsindən çox ödəyəndə, artıq ödənilmiş pul Kredit xətti və ya Taksit əməliyyatları üzrə borcun silinməsinə gedir... Bundan sonra Kredit xətti və ya Taksit əməliyyatları üzrə borcun qalan hissəsi **həmin bənddə yazılmış qaydada** yenilənmiş qrafik əsasında ödənilir.
- **Nə səhvdir və real risk:** Həm **`27.15`**, həm **`27.16`** müqavilə bənd nömrələri silinib, lakin son cümlədəki **`"həmin bənddə"`** istinadı qalıb — oxucu hansı bəndə istinad edildiyini görə bilmir.

---

### Misal 7 — Hüquqi qoruma dairəsinin dəyişməsi və `"qabaqcadan"` şərtinin atılması (*Şərt/İstisna + Məna itkisi*)
- **Model:** `deepseek-chat` (Kommersiya API, `v4`) · **ID:** `qanun_74ac01e376` · **Domen:** `qanun` · **Səviyyə:** `uşaq`
- **Orijinal:**
  > 2.3. Bələdiyyə üzvü bələdiyyənin, bələdiyyənin iclasları arasındakı dövrdə isə bələdiyyə sədrinin **qabaqcadan** razılığı olmadan **əmək müqaviləsi ilə** işlədiyi yerdə **müdiriyyətin təşəbbüsü ilə** işdən çıxarıla bilməz, yaxud **intizam tənbehi qaydasında** azmaaşlı işə keçirilə bilməz.
- **Model çıxışı:**
  > Bələdiyyə üzvü işlədiyi yerdən **öz istəyi olmadan** çıxarıla bilməz. Amma bunun üçün bələdiyyənin razılığı lazımdır. Bələdiyyə iclasları arasındakı dövrdə isə bələdiyyə sədrinin razılığı lazımdır. Razılıq olmadan onu işdən çıxara bilməzlər. Razılıq olmadan onu daha az maaşlı işə də keçirə bilməzlər. **Bu, intizam tənbehi (işdə səhvə görə cəza) qaydasında da belədir.**
- **Nə səhvdir və real risk:** (1) **`"qabaqcadan"`** (əvvəlcədən razılıq) tələbi atılıb; (2) `"müdiriyyətin təşəbbüsü ilə"` → `"öz istəyi olmadan"` şəklində genişləndirilib; (3) Yalnız intizam tənbehinə aid olan ikinci məhdudiyyət bütün köçürmələrə şamil edilib (`"...da belədir"`).

---

### Misal 8 — Məcburi 7 iş günü bildiriş müddətinin itməsi və türk kalkası (*Şərt/İstisna + Dil/Kalka*)
- **Model:** `deepseek-chat` (Kommersiya API, `v4`) · **ID:** `bank_e85f3054d9` (PAŞA Bank bənd 4.3) · **Domen:** `bank` · **Səviyyə:** `uşaq`
- **Orijinal hissə:** `Müraciətə baxılması bu müddətdə mümkün olmadığı halda həmin müddətdən gec olmayaraq... Müştəriyə məlumat verir.`
- **Model çıxışı (hissə):**
  > Bank şikayəti alandan sonra **7 (yeddi) iş günü içində** ona baxır. Sonra Müştəriyə nəticəni deyir. Əgər bu müddətdə baxmaq mümkün olmasa, Bank **gecikmədən** Müştəriyə xəbər verir.
- **Nə səhvdir və real risk:** Bank üçün hüquqi öhdəlik olan **"7 iş günündən gec olmayaraq bildiriş vermək"** müddəti qeyri-müəyyən `"gecikmədən"` sözü ilə əvəzlənib; əlavə olaraq Azərbaycan ədəbi dilində kalka sayılan `"iş günü içində"` (`ərzində` əvəzinə) işlənib.

---

### Misal 9 — Bənd nömrəsinin sinif səviyyəsi kimi halüsinasiyası (*Halüsinasiya + Səviyyə*)
- **Model:** `Qwen/Qwen2.5-1.5B-Instruct` (Zero-Shot, `v4`) · **ID:** `bank_da0bb31cfd` (`bank_002`, Unibank bənd 5.2) · **Domen:** `bank` · **Səviyyə:** `uşaq`
- **Model çıxışı (hissə):**
  > **Bu mətn 5.2. sinif oxu səviyyəsidir. Bu oxu səviyyəsi üçün sadələşdirilməsi:**  
  > 5.2. Bank, Müştəri ilə üçüncü şəxslər arasında olan əlaqələrə görə...
- **Nə səhvdir və real risk:** Kiçik açıq model bank müqaviləsinin `5.2.` bənd nömrəsini məktəb sinfi kimi halüsinasiya edib (`"5.2. sinif"`), prompt təlimatını təkrarlayıb və mətni sadələşdirmədən köçürüb (Qwen2.5-1.5B-də 87.7% halüsinasiya nisbəti).

---

### Misal 10 — Ən güclü frontier modellərdə belə qalan incə səhvlər: qeyri-dəqiq maliyyə izahı və qayda-4 pozuntusu (*Halüsinasiya / Səviyyə*)
- **Model A:** `Gemini Neon (High)` · **ID:** `bank_b314413265` (Rabitabank bənd 11.8.4) · **Domen:** `bank` · **Səviyyə:** `uşaq`
  - **Çıxış hissəsi:** `Bu faiz kreditin ödənilməyən əsas məbləği (faizsiz borc) üçün hesablanır.`
  - **İzah:** Kreditin *əsas məbləği* (principal) "faizsiz borc" deyil, borcalanın götürdüyü ilkin əsas borcdur — `usaq` səviyyəsi üçün izah əlavə edərkən maliyyə termininin mənası sürüşüb.
- **Model B:** `GPT-6.2 Sol (High)` · **ID:** `qanun_f0b12bd032` · **Domen:** `qanun` · **Səviyyə:** `uşaq`
  - **Çıxış hissəsi:** `5. İdxal malların xaricdən ölkəyə gətirilməsi deməkdir. Araşdırılan məhsulun idxalı artır. ... Səbəbli əlaqə bir hadisənin digərinə səbəb olmasıdır. ... Yerli sənaye ölkə daxilindəki sənaye istehsalıdır.`
  - **İzah:** `v4` Qayda 4 ("izah iki bağlı cümlənin arasına ayrıca cümlə kimi qoyulmur") pozularaq 3 müstəqil tərif cümləsi mətnin içinə daxil edilib (bu vərdiş `GPT-6.2 Sol`-da `usaq` çıxışlarının uzunluğunu orijinalın 1.51 qatına çıxarır).

*(Bonus xəbər misalı — `deepseek-chat`, `xeber_5a1db496ab`, `uşaq`: Zərərçəkmişin iddiası olan `"naməlum şəxs tələsik ona yaxınlaşaraq əlini çiyninə toxundurub"` cümləsində sitat aidiyyəti itirilərək `"O dayandıqda isə naməlum şəxs tələsik ona yaxınlaşıb. Əlini çiyninə toxundurub."` şəklində obyektiv fakt kimi təqdim olunub.)*
