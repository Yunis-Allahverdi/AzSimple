# Benchmark 50 — 15 İctimai Bank / Maliyyə Bəndi (Təsdiq üçün)

Bütün bəndlər 2026-cı ildə bankların rəsmi saytlarında ictimai dərc olunmuş **Standart / Ümumi Şərtlər** PDF sənədlərindən (`robots.txt` yoxlanılıb) çıxarılıb. Məxfi müştəri sənədi yoxdur və `data/raw/bank.txt` ilə 0 kəsişmə var.

### 1. `bank_d77d016c63` — ABB — Kredit xətti və Taksit ödəniş qrafiki
- **Mənbə:** ABB Standart Şərtlər (17.09.2026, bənd 27.16) | https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf
- **Mətn (83 söz):**
  > 27.16. Rəsmi gəliri olmayan müştərilərə münasibətdə təqdim edilmiş Kredit xətti üzrə istifadə olunmuş kredit məbləği Standart Şərtlərin 27.12-ci bəndinə uyğun müəyyən olunmuş güzəşt müddəti ərzində tam olaraq qaytarılmadıqda, Kredit xəttindən hər istifadədən sonra ABB-nin Müştəriyə göndərdiyi SMS-də göstərilən və ya Müştərinin Şəxsi kabinetində əks olunan annuitet ödəniş qrafikinə müvafiq olaraq 18 (on səkkiz) ay ərzində, Taksit əməliyyatları üzrə istifadə olunmuş kredit məbləğinin isə aylara bölünmüş müvafiq hissəsi faizlər hesablanmadan istifadə tarixindən sonrakı aydan başlamaqla, hər ayın 10-dan gec olmayaraq Müştəri tərəfindən ABB-yə qaytarılmalıdır.
- **Kritik elementlər (tələlər):** Şərt: rəsmi gəliri olmayan müştərilər + güzəşt müddəti ərzində tam qaytarılmadıqda · 18 ay annuitet qrafiki (Kredit xətti) vs faizsiz aylıq bölgü (Taksit) · Son ödəniş günü: hər ayın 10-dan gec olmayaraq

### 2. `bank_c6b5560f0e` — ABB — Müqavilə ləğv edildikdə əməliyyatların dayandırılması
- **Mənbə:** ABB Standart Şərtlər (17.09.2026, bənd 21.1.10) | https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf
- **Mətn (64 söz):**
  > 21.1.10. Müvafiq Müqavilə Standart Şərtlərin 21.1.3.3-cü, 21.1.3.4-cü, 21.1.9.1-ci və 21.1.9.2-ci yarımbəndlərinə əsasən ləğv edildiyi hallarda, Müştərinin Hesabındakı/Kart hesabındakı aktiv və passivləri üzrə əməliyyatlar, o cümlədən depozit faizlərinin ödənilməsi, Hesab/Kart hesabı üzrə Müştəri tapşırıqlarının yerinə yetirilməsi ABB tərəfindən birtərəfli qaydada dayandırılır və Müştəridən ABB qarşısındakı kredit öhdəliklərinin vaxtından əvvəl ödənilməsi tələb edilir. Qanunvericiliklə və daxili qaydalarla tələb olunduğu hallarda bu barədə müvafiq orqanlara məlumat verilir.
- **Kritik elementlər (tələlər):** Yalnız göstərilən 4 yarımbənd əsasında ləğv edildiyi hallarda tətbiq olunur · Birtərəfli dayandırma: hesab/kart əməliyyatları + depozit faizləri + tapşırıqlar · Kreditin vaxtından əvvəl ödənilməsi tələbi + müvafiq orqanlara məlumat şərti

### 3. `bank_f8ae41af0d` — ABB — Müqavilə ləğv edildikdə hesab qalığının qaytarılması
- **Mənbə:** ABB Standart Şərtlər (17.09.2026, bənd 21.1.5) | https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf
- **Mətn (66 söz):**
  > 21.1.5. Müvafiq Müqavilə ləğv edildikdə ABB Hesabdakı pul vəsaitinin qalığını Müştəriyə verir və ya Müştərinin göstərişi ilə onun müvafiq yazılı ərizəsinin alındığı gündən ən geci 7 (yeddi) təqvim günü keçənədək başqa hesaba köçürür. Hesabın qalığı Müştəri tərəfindən geri alınmadıqda və ya vəsaitin köçürülməli olan yeni hesab ABB-yə bildirilmədikdə, həmin vəsait müvafiq müştəri kateqoriyasının bağlanmış hesablarının uçotu aparılan hesaba köçürülür və Müştəriyə bu barədə yazılı məlumat verilir.
- **Kritik elementlər (tələlər):** Müddət: yazılı ərizə alındığı gündən ən geci 7 təqvim günü keçənədək · İki şərt: qalıq geri alınmadıqda VƏ YA yeni hesab bildirilmədikdə · Nəticə: bağlanmış hesablar uçot hesabına köçürülür + yazılı məlumat verilir

### 4. `bank_493abbcb27` — ABB — Kart hesabı müqaviləsinin qüvvədən düşmə müddəti
- **Mənbə:** ABB Standart Şərtlər (17.09.2026, bənd 21.1.6) | https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf
- **Mətn (68 söz):**
  > 21.1.6. Kart hesabının açılmasına dair müvafiq Müqavilə imzalandığı tarixdən qüvvəyə minir və Ödəniş kartının istifadə müddətinin bitdiyi gündən 45 (qırx beş) gün sonra (Kart hesabına Priority Pass kartları bağlandıqda 60 (altmış) gün) qüvvədən düşmüş sayılır, bir şərtlə ki, Müştəri müvafiq Müqavilə qüvvədə olan müddət ərzində yeni Ödəniş kartının buraxılması barədə ABB-yə ərizə ilə müraciət etməsin və ABB tərəfindən ona yeni Ödəniş kartının verilməsi barədə müsbət qərar qəbul edilməsin.
- **Kritik elementlər (tələlər):** 45 gün sonra qüvvədən düşür; istisna: Priority Pass bağlıdırsa 60 gün · İkiqat şərt (bir şərtlə ki): yeni kart ərizəsi verilməsin VƏ müsbət qərar qəbul edilməsin

### 5. `bank_c7222ecaa6` — ABB — Artıq ödənilmiş məbləğin kredit borcuna yönəldilməsi
- **Mənbə:** ABB Standart Şərtlər (17.09.2026, bənd 27.18) | https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf
- **Mətn (71 söz):**
  > 27.18. Müştəri Standart Şərtlərin 27.15-ci və 27.16-cı bəndlərində qeyd olunmuş aylıq annuitet məbləğindən və ya Taksit əməliyyatları üzrə istifadə olunmuş kredit məbləğinin aylara bölünmüş müvafiq hissəsindən artıq miqdarda ödəniş həyata keçirdikdə, artıq ödənilmiş vəsait Kredit xətti və ya Taksit əməliyyatları üzrə müvafiq borcun (yaranmasının təqvim ardıcıllığı qaydasında) silinməsinə yönəldilir və Kredit xətti və ya Taksit əməliyyatları üzrə borcun qalıq hissəsinin ödənilməsi həmin bənddə qeyd edilmiş qaydada yenilənmiş qrafik əsasında həyata keçirilir.
- **Kritik elementlər (tələlər):** Artıq ödəniş yaranmanın təqvim ardıcıllığı qaydasında silinir · Qalıq borc yenilənmiş qrafik əsasında ödənilir · Bənd istinadları: 27.15 və 27.16

### 6. `bank_b314413265` — Rabitabank — Gecikdirilmə faizinin yuxarı həddi və 180 gün limiti
- **Mənbə:** Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 11.8.4) | https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf
- **Mətn (60 söz):**
  > 11.8.4. Bu Müqavilə üzrə verilmiş Kreditin müddəti bitdikdə və Müştəri kredit borcunu ödəmədikdə, Kreditin ödənilməyən əsas məbləği üçün illik faiz dərəcəsinə 5 (beş) faiz bəndi əlavə edilməklə hesablanan məbləğdən çox olmamaq şərtilə gecikdirilmə faizi hesablanır. Bu halda Bank tərəfindən əlavə dəbbə pulu (cərimə, penya), komissiya və ya digər formada hər hansı ödəniş tələb edilmir. Gecikdirilmə faizləri 180 gündən artıq hesablanmır.
- **Kritik elementlər (tələlər):** Yalnız ödənilməyən əsas məbləğə hesablanır · İllik faiz dərəcəsi + 5 faiz bəndindən ÇOX OLMAMAQ şərtilə (5% özü deyil!) · Əlavə dəbbə pulu/komissiya tələb edilmir; maksimum 180 gün limiti

### 7. `bank_88b82645b7` — Rabitabank — Kart qalığına hesablanan faiz şərtləri
- **Mənbə:** Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 8.6.22) | https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf
- **Mətn (69 söz):**
  > 8.6.22. Kart hesabında Müştərinin şəxsi vəsaiti olduqda, sadə kartlar üzrə həmin vəsaitin minimum 100 AZN maksimum 10000 AZN olan hissəsinə illik 4%, Premium kart olduqda isə minimum 100 AZN maksimum 50000 AZN olan hissəsinə illik 6% faiz hesablanır. Bu Bankın hüququdur, vəzifəsi deyildir. Bank müvafiq faizlərin hesablanmasını birtərəfli qaydada dayandıra və ya faiz şərtlərini artıra, azalda bilər. Faizlərin hesablanması, ödənilməsi və hesablamanın dayandırılması Ümumi şərtlərin 8.5.2.-8.5.7. bəndləri ilə tənzimlənir.
- **Kritik elementlər (tələlər):** Sadə kart: 100–10000 AZN hissəsinə illik 4%; Premium kart: 100–50000 AZN hissəsinə illik 6% · Bankın hüququdur, vəzifəsi deyildir (birtərəfli dayandıra/artıra/azalda bilər) · Bənd istinadı: 8.5.2–8.5.7

### 8. `bank_084449b4c9` — Rabitabank — Milli valyutada əmanət faizlərinin vergidən azad edilməsi
- **Mənbə:** Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 12.13) | https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf
- **Mətn (51 söz):**
  > 12.13. Fiziki şəxs olan Müştərinin Bankda milli valyutada olan əmanəti üzrə hesablanan aylıq faiz gəlirlərinin 200 manatadək olan hissəsi, habelə Bankda milli valyutada olan əmanəti 18 ay və daha artıq müddətə yerləşdirildikdə və əmanətin məbləği 18 aydan tez olmayaraq ödənildikdə hesablanan faiz gəlirlərinin tam hissəsi qanunvericilikdə nəzərdə tutulmuş müddətə vergidən azaddır.
- **Kritik elementlər (tələlər):** Yalnız fiziki şəxs + milli valyutada (manat) əmanət · Aylıq faiz gəlirinin 200 manatadək hissəsi vergidən azaddır · Tam azadolma şərti: 18 ay və daha artıq müddətə yerləşdirilməli VƏ 18 aydan tez ödənilməməli

### 9. `bank_9f2f9ca85c` — Rabitabank — 30 gün ərzində kreditdən imtina hüququ
- **Mənbə:** Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 4.45) | https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf
- **Mətn (73 söz):**
  > 4.45. Müştərinin müvafiq Razılaşma üzrə kreditin ona verildiyi gündən 30 (otuz) gün müddətində hər hansı bir səbəb göstərmədən kreditdən imtina etmək hüququ vardır. Bu halda, Müştəri kredit üzrə verilmiş pul vəsaitini və həmin pul vəsaitinin verildiyi gündən qaytarıldığı günədək hesablanan faizləri ödəməlidir. Bu bəndin birinci cümləsində qeyd edilən hal baş verdikdə Bank Müştəridən, tətbiq edilmişdirsə, dövlət rüsumu və xidmət haqlarının məbləği istisna olmaqla kompensasiya və ya hər hansı digər ödənişin edilməsini tələb etmir.
- **Kritik elementlər (tələlər):** Müddət: verildiyi gündən 30 gün (səbəb göstərmədən) · Ödənilməli: əsas məbləğ + verildiyi gündən qaytarıldığı günədək hesablanan faizlər · İstisna: dövlət rüsumu və xidmət haqları (tətbiq edilmişdirsə) istisna olmaqla əlavə kompensasiya yoxdur

### 10. `bank_08662a88bc` — Rabitabank — Əmanət girovu ilə təmin edilən kredit
- **Mənbə:** Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 9.23) | https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf
- **Mətn (58 söz):**
  > 9.23. Kredit Müştərinin Bankdakı əmanət hesabı ilə təmin edildikdə, Müştərinin əmanətinin girov götürülməsi ilə bağlı Bankla girov müqaviləsi bağlanılır və müvafiq əmanət hesabı bloklaşdırılır. Girovla bağlı tərəflər arasında yaranmış münasibətlər ayrıca girov müqaviləsi ilə tənzimlənir. Kreditdən istifadəyə görə hesablanmış faizlər və ya kredit məbləğinin əsas borc hissəsi Bank tərəfindən girov predmeti olan əmanətin faizləri və əsas məbləğindən silinir.
- **Kritik elementlər (tələlər):** Şərt: kredit əmanət hesabı ilə təmin edildikdə · Əmanət hesabı bloklaşdırılır + ayrıca girov müqaviləsi bağlanır · Silinmə mənbəyi: girov qoyulmuş əmanətin faizləri və əsas məbləği

### 11. `bank_afa6b5f870` — PAŞA Bank — Şərtlərin pozulması zamanı faiz dərəcəsinin artırılması
- **Mənbə:** PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 12.7) | https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf
- **Mətn (73 söz):**
  > 12.7. Müştəri bu müqaviləni imzalamaqla qəbul və təsdiq edir ki, öhdəlik yaradan müqavilə üzrə müqavilə şərtlərinin pozulmasına görə öhdəlik yaradan müqavilənin faiz dərəcəsi Bank tərəfindən 5%-ə qədər, həmçinin bu Müqavilədə nəzərdə tutulan hallarda və qaydada birtərəfli qaydada artırıla bilər. Bu halda və ya hər hansı səbəbdən öhdəlik yaradan müqavilə üzrə faiz dərəcəsi artırılarsa, Müştəri bu Müqavilə üzrə təminat verdiyi öhdəlik həcminin müvafiq şəkildə artdığı halda həmin hissədə də öhdəliyini icra edəcəyinə zəmanət verir.
- **Kritik elementlər (tələlər):** 5%-ə qədər birtərəfli artırma hüququ (müqavilə şərtləri pozulduqda və ya nəzərdə tutulan hallarda) · Zəmanət: faiz artırılarsa, artan hissəyə də öhdəlik şamil olunur

### 12. `bank_b529050336` — PAŞA Bank — Əmanətlərin Sığortalanması Fondunun kompensasiya valyutası
- **Mənbə:** PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 6.9) | https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf
- **Mətn (74 söz):**
  > 6.9. Fond kompensasiyanı milli valyutada olan əmanət üzrə manatla, ABŞ dollarında olan əmanət üzrə ABŞ dollarında, AVRO-da olan əmanət üzrə isə AVRO-da Müştəriyə ödəyir. Əmanət ABŞ dolları və ya AVRO-da olmadıqda kompensasiya bu valyutaların biri ilə sığorta hadisəsinin baş verdiyi günə Azərbaycan Respublikası Mərkəzi Bankının müvafiq valyutalar üzrə müəyyən etdiyi rəsmi məzənnələr əsasında hesablanmış çarpaz məzənnə üzrə hesablanır və ödənilir. Fond əmanət üzrə faizləri sığorta hadisəsinin baş verdiyi günə qədər hesablanmış məbləğdə Müştəriyə ödəyir.
- **Kritik elementlər (tələlər):** Valyuta qaydası: manat→manat, USD→USD, AVRO→AVRO; digər xarici valyuta→USD və ya AVRO çarpaz məzənnə ilə · Məzənnə tarixi: sığorta hadisəsinin baş verdiyi günə Mərkəzi Bankın rəsmi məzənnəsi · Faiz limiti: yalnız sığorta hadisəsinin baş verdiyi günə qədər hesablanmış məbləğ

### 13. `bank_e85f3054d9` — PAŞA Bank — Müştəri şikayətlərinə baxılma müddəti
- **Mənbə:** PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 4.3) | https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf
- **Mətn (53 söz):**
  > 4.3. Bank Müştəri tərəfindən şikayətin daxil olduğu tarixdən 7 (yeddi) iş günü müddətində müraciətə baxır və nəticəsi barədə Müştərini məlumatlandırır. Müraciətə baxılması bu müddətdə mümkün olmadığı halda həmin müddətdən gec olmayaraq şikayətə baxılması müddətinin artırılmasının səbəblərini əsaslandırmaqla şikayətə baxılması müddəti barədə Müştəriyə məlumat verir. Banka şikayətin verilməsi Müştərinin məhkəməyə şikayət vermək hüququnu məhdudlaşdırmır.
- **Kritik elementlər (tələlər):** 7 iş günü (təqvim günü deyil!) · Uzatma şərti: 7 iş günündən gec olmayaraq səbəbləri əsaslandırmaqla bildiriş · Hüququn qorunması: məhkəməyə müraciət hüququnu məhdudlaşdırmır

### 14. `bank_9e5b7c0160` — PAŞA Bank — Valyuta fərqi zamanı girov vəsaitinin akseptsiz silinməsi
- **Mənbə:** PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 12.8) | https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf
- **Mətn (57 söz):**
  > 12.8. Müştərinin Bank qarşısında olan öhdəliklərinin icra edilməli olduğu valyuta ilə girov predmeti olan pul vəsaitinin valyutası fərqləndiyi halda, Bank tərəfindən Girov predmeti olan pul vəsaitinin akseptsiz qaydada silinməsi (əməliyyatı) Bankın silinmə gününə olan kommersiya məzənnəsi və qüvvədə olan tariflərinə uyğun şəkildə öhdəliklərinin icra edilməli olduğu valyutaya mübadilə edilərək həyata keçirilir (Girov predmeti olan pul vəsaitinə münasibətdə).
- **Kritik elementlər (tələlər):** Şərt: öhdəlik valyutası ilə girov pul vəsaitinin valyutası fərqləndikdə · Akseptsiz (razılıq olmadan) silinmə · Məzənnə: silinmə gününə Bankın kommersiya məzənnəsi (Mərkəzi Bank deyil!) + qüvvədə olan tariflər

### 15. `bank_c4cb7161dd` — PAŞA Bank — PİN kodun 3 dəfə səhv yığılması və bərpa
- **Mənbə:** PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 2.8) | https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf
- **Mətn (46 söz):**
  > 2.8. Kartın PİN kodu Müştəri tərəfindən 3 (üç) dəfə düzgün yığılmadıqda Kart bloklaşdırılır. Müştəri Bankla telefon vasitəsi ilə əlaqə saxlayaraq identifikasiya prosesini uğurla keçməklə, Mobil Bankçılıq xidməti üzrə müraciət edir və ya öz şəxsiyyətini təsdiq edən sənədlə Banka müraciət etməklə Kartın PİN kodunu bərpa edə bilər.
- **Kritik elementlər (tələlər):** 3 dəfə düzgün yığılmadıqda bloklaşdırılır · 3 bərpa yolu: telefon (+ identifikasiya), Mobil Bankçılıq, şəxsiyyət sənədi ilə Banka müraciət
