"""AzSimple Hissə 3 — 50 mürəkkəb mətnlik benchmark hovuzunun qurulması (20 qanun, 15 bank, 15 xəbər).

Xüsusiyyətlər:
  - Bütün qanun (20) və xəbər (15) mətnləri `data/sources/sources.jsonl` (və test.jsonl)
    daxilindəki `sha1("42" + id) % 100 < 10` (yalnız test split) qrupundan seçilib.
    Yəni Hissə 2 bütün 964 mənbəni yenidən generasiya edib `export_train.py` işlətsə belə,
    bu mətnlər heç vaxt `train.jsonl` və ya `val.jsonl`-a düşməyəcək (0% data leakage).
  - Bütün 15 bank mətni 2026-cı ilin ictimai Azərbaycan banklarının rəsmi "Standart / Ümumi Şərtlər"
    PDF sənədlərindən (ABB, Rabitabank, PAŞA Bank — robots.txt yoxlanılıb, ictimai sənədlər)
    götürülüb və `data/raw/bank.txt` (train-də olan 4 Unibank bəndi) ilə 0 kəsişməsi var.
  - Hər 50 mətn üçün avtomatik + strukturlaşdırılmış "kritik elementlər" siyahısı çıxarılır.

İstifadə:
    python3 src/benchmark/build_benchmark_50.py
"""

import hashlib
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "src"))
from checks import ATTR_SRC_RE, NUMBER_RE, PROTECTED_WORDS, az_lower, ENUM_PREFIX_RE

# 20 leakage-free qanun IDs (all verified bucket < 10 -> guaranteed test-only)
QANUN_IDS = [
    "qanun_55c3a15bc4",  # pv0=True, test.jsonl, matches pilot law_003 (Əmək Məcəlləsi m.15)
    "qanun_08edbf8139",  # pv0=True, test.jsonl
    "qanun_d1ac8876bf",  # pv0=True, test.jsonl
    "qanun_0d71f8e573",  # pv0=True, test.jsonl
    "qanun_e61ca5eccc",  # pv0=True, test.jsonl
    "qanun_5a88098375",
    "qanun_ebf4ecc603",
    "qanun_1ed43b1ae6",
    "qanun_da801c4735",
    "qanun_74ac01e376",
    "qanun_8af53e0ce9",
    "qanun_bf9f3b34ee",
    "qanun_f0b12bd032",
    "qanun_cf904a0529",
    "qanun_11af0d35ce",
    "qanun_6b9d70ae36",
    "qanun_ce23b7f879",
    "qanun_23877649aa",
    "qanun_8bb96d0e62",
    "qanun_d1dc3d5fe4",
]

# 15 leakage-free xeber IDs (all verified bucket < 10 -> guaranteed test-only)
XEBER_IDS = [
    "xeber_8e70727e12",  # pv0=True, test.jsonl
    "xeber_5cea8622fd",  # pv0=True, test.jsonl
    "xeber_ad15873de6",  # pv0=True, test.jsonl
    "xeber_5a1db496ab",  # pv0=True, test.jsonl
    "xeber_d85a38de8e",  # pv0=True, test.jsonl
    "xeber_37f5d764a8",  # pv0=True, test.jsonl
    "xeber_55ad67be5e",  # pv0=True, test.jsonl
    "xeber_c67cc8913f",  # pv0=True, test.jsonl
    "xeber_62c4cf0295",
    "xeber_2f023c4210",
    "xeber_7ceffc931f",
    "xeber_b673a0e437",
    "xeber_5ea289fc05",
    "xeber_93c5905169",
    "xeber_cdc78d5bf5",
]

# 15 real public Azerbaijani banking clauses (5 ABB + 5 Rabitabank + 5 PASHA Bank, 2026 official PDFs)
ABB_URL = "https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf"
RABITA_URL = "https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf"
PASHA_URL = "https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf"

BANK_ITEMS = [
    # --- ABB (5 clauses) ---
    {
        "source": f"ABB Standart Şərtlər (17.09.2026, bənd 27.16) | {ABB_URL}",
        "title": "ABB — Kredit xətti və Taksit ödəniş qrafiki",
        "text": (
            "27.16. Rəsmi gəliri olmayan müştərilərə münasibətdə təqdim edilmiş Kredit xətti üzrə "
            "istifadə olunmuş kredit məbləği Standart Şərtlərin 27.12-ci bəndinə uyğun müəyyən olunmuş "
            "güzəşt müddəti ərzində tam olaraq qaytarılmadıqda, Kredit xəttindən hər istifadədən sonra "
            "ABB-nin Müştəriyə göndərdiyi SMS-də göstərilən və ya Müştərinin Şəxsi kabinetində əks "
            "olunan annuitet ödəniş qrafikinə müvafiq olaraq 18 (on səkkiz) ay ərzində, Taksit "
            "əməliyyatları üzrə istifadə olunmuş kredit məbləğinin isə aylara bölünmüş müvafiq hissəsi "
            "faizlər hesablanmadan istifadə tarixindən sonrakı aydan başlamaqla, hər ayın 10-dan gec "
            "olmayaraq Müştəri tərəfindən ABB-yə qaytarılmalıdır."
        ),
        "manual_traps": [
            "Şərt: rəsmi gəliri olmayan müştərilər + güzəşt müddəti ərzində tam qaytarılmadıqda",
            "18 ay annuitet qrafiki (Kredit xətti) vs faizsiz aylıq bölgü (Taksit)",
            "Son ödəniş günü: hər ayın 10-dan gec olmayaraq",
        ],
    },
    {
        "source": f"ABB Standart Şərtlər (17.09.2026, bənd 21.1.10) | {ABB_URL}",
        "title": "ABB — Müqavilə ləğv edildikdə əməliyyatların dayandırılması",
        "text": (
            "21.1.10. Müvafiq Müqavilə Standart Şərtlərin 21.1.3.3-cü, 21.1.3.4-cü, 21.1.9.1-ci və "
            "21.1.9.2-ci yarımbəndlərinə əsasən ləğv edildiyi hallarda, Müştərinin Hesabındakı/Kart "
            "hesabındakı aktiv və passivləri üzrə əməliyyatlar, o cümlədən depozit faizlərinin "
            "ödənilməsi, Hesab/Kart hesabı üzrə Müştəri tapşırıqlarının yerinə yetirilməsi ABB "
            "tərəfindən birtərəfli qaydada dayandırılır və Müştəridən ABB qarşısındakı kredit "
            "öhdəliklərinin vaxtından əvvəl ödənilməsi tələb edilir. Qanunvericiliklə və daxili "
            "qaydalarla tələb olunduğu hallarda bu barədə müvafiq orqanlara məlumat verilir."
        ),
        "manual_traps": [
            "Yalnız göstərilən 4 yarımbənd əsasında ləğv edildiyi hallarda tətbiq olunur",
            "Birtərəfli dayandırma: hesab/kart əməliyyatları + depozit faizləri + tapşırıqlar",
            "Kreditin vaxtından əvvəl ödənilməsi tələbi + müvafiq orqanlara məlumat şərti",
        ],
    },
    {
        "source": f"ABB Standart Şərtlər (17.09.2026, bənd 21.1.5) | {ABB_URL}",
        "title": "ABB — Müqavilə ləğv edildikdə hesab qalığının qaytarılması",
        "text": (
            "21.1.5. Müvafiq Müqavilə ləğv edildikdə ABB Hesabdakı pul vəsaitinin qalığını Müştəriyə "
            "verir və ya Müştərinin göstərişi ilə onun müvafiq yazılı ərizəsinin alındığı gündən ən "
            "geci 7 (yeddi) təqvim günü keçənədək başqa hesaba köçürür. Hesabın qalığı Müştəri "
            "tərəfindən geri alınmadıqda və ya vəsaitin köçürülməli olan yeni hesab ABB-yə "
            "bildirilmədikdə, həmin vəsait müvafiq müştəri kateqoriyasının bağlanmış hesablarının "
            "uçotu aparılan hesaba köçürülür və Müştəriyə bu barədə yazılı məlumat verilir."
        ),
        "manual_traps": [
            "Müddət: yazılı ərizə alındığı gündən ən geci 7 təqvim günü keçənədək",
            "İki şərt: qalıq geri alınmadıqda VƏ YA yeni hesab bildirilmədikdə",
            "Nəticə: bağlanmış hesablar uçot hesabına köçürülür + yazılı məlumat verilir",
        ],
    },
    {
        "source": f"ABB Standart Şərtlər (17.09.2026, bənd 21.1.6) | {ABB_URL}",
        "title": "ABB — Kart hesabı müqaviləsinin qüvvədən düşmə müddəti",
        "text": (
            "21.1.6. Kart hesabının açılmasına dair müvafiq Müqavilə imzalandığı tarixdən qüvvəyə "
            "minir və Ödəniş kartının istifadə müddətinin bitdiyi gündən 45 (qırx beş) gün sonra "
            "(Kart hesabına Priority Pass kartları bağlandıqda 60 (altmış) gün) qüvvədən düşmüş "
            "sayılır, bir şərtlə ki, Müştəri müvafiq Müqavilə qüvvədə olan müddət ərzində yeni "
            "Ödəniş kartının buraxılması barədə ABB-yə ərizə ilə müraciət etməsin və ABB tərəfindən "
            "ona yeni Ödəniş kartının verilməsi barədə müsbət qərar qəbul edilməsin."
        ),
        "manual_traps": [
            "45 gün sonra qüvvədən düşür; istisna: Priority Pass bağlıdırsa 60 gün",
            "İkiqat şərt (bir şərtlə ki): yeni kart ərizəsi verilməsin VƏ müsbət qərar qəbul edilməsin",
        ],
    },
    {
        "source": f"ABB Standart Şərtlər (17.09.2026, bənd 27.18) | {ABB_URL}",
        "title": "ABB — Artıq ödənilmiş məbləğin kredit borcuna yönəldilməsi",
        "text": (
            "27.18. Müştəri Standart Şərtlərin 27.15-ci və 27.16-cı bəndlərində qeyd olunmuş aylıq "
            "annuitet məbləğindən və ya Taksit əməliyyatları üzrə istifadə olunmuş kredit məbləğinin "
            "aylara bölünmüş müvafiq hissəsindən artıq miqdarda ödəniş həyata keçirdikdə, artıq "
            "ödənilmiş vəsait Kredit xətti və ya Taksit əməliyyatları üzrə müvafiq borcun "
            "(yaranmasının təqvim ardıcıllığı qaydasında) silinməsinə yönəldilir və Kredit xətti və "
            "ya Taksit əməliyyatları üzrə borcun qalıq hissəsinin ödənilməsi həmin bənddə qeyd "
            "edilmiş qaydada yenilənmiş qrafik əsasında həyata keçirilir."
        ),
        "manual_traps": [
            "Artıq ödəniş yaranmanın təqvim ardıcıllığı qaydasında silinir",
            "Qalıq borc yenilənmiş qrafik əsasında ödənilir",
            "Bənd istinadları: 27.15 və 27.16",
        ],
    },
    # --- Rabitabank (5 clauses) ---
    {
        "source": f"Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 11.8.4) | {RABITA_URL}",
        "title": "Rabitabank — Gecikdirilmə faizinin yuxarı həddi və 180 gün limiti",
        "text": (
            "11.8.4. Bu Müqavilə üzrə verilmiş Kreditin müddəti bitdikdə və Müştəri kredit borcunu "
            "ödəmədikdə, Kreditin ödənilməyən əsas məbləği üçün illik faiz dərəcəsinə 5 (beş) faiz "
            "bəndi əlavə edilməklə hesablanan məbləğdən çox olmamaq şərtilə gecikdirilmə faizi "
            "hesablanır. Bu halda Bank tərəfindən əlavə dəbbə pulu (cərimə, penya), komissiya və ya "
            "digər formada hər hansı ödəniş tələb edilmir. Gecikdirilmə faizləri 180 gündən artıq "
            "hesablanmır."
        ),
        "manual_traps": [
            "Yalnız ödənilməyən əsas məbləğə hesablanır",
            "İllik faiz dərəcəsi + 5 faiz bəndindən ÇOX OLMAMAQ şərtilə (5% özü deyil!)",
            "Əlavə dəbbə pulu/komissiya tələb edilmir; maksimum 180 gün limiti",
        ],
    },
    {
        "source": f"Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 8.6.22) | {RABITA_URL}",
        "title": "Rabitabank — Kart qalığına hesablanan faiz şərtləri",
        "text": (
            "8.6.22. Kart hesabında Müştərinin şəxsi vəsaiti olduqda, sadə kartlar üzrə həmin "
            "vəsaitin minimum 100 AZN maksimum 10000 AZN olan hissəsinə illik 4%, Premium kart "
            "olduqda isə minimum 100 AZN maksimum 50000 AZN olan hissəsinə illik 6% faiz hesablanır. "
            "Bu Bankın hüququdur, vəzifəsi deyildir. Bank müvafiq faizlərin hesablanmasını birtərəfli "
            "qaydada dayandıra və ya faiz şərtlərini artıra, azalda bilər. Faizlərin hesablanması, "
            "ödənilməsi və hesablamanın dayandırılması Ümumi şərtlərin 8.5.2.-8.5.7. bəndləri ilə "
            "tənzimlənir."
        ),
        "manual_traps": [
            "Sadə kart: 100–10000 AZN hissəsinə illik 4%; Premium kart: 100–50000 AZN hissəsinə illik 6%",
            "Bankın hüququdur, vəzifəsi deyildir (birtərəfli dayandıra/artıra/azalda bilər)",
            "Bənd istinadı: 8.5.2–8.5.7",
        ],
    },
    {
        "source": f"Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 12.13) | {RABITA_URL}",
        "title": "Rabitabank — Milli valyutada əmanət faizlərinin vergidən azad edilməsi",
        "text": (
            "12.13. Fiziki şəxs olan Müştərinin Bankda milli valyutada olan əmanəti üzrə hesablanan "
            "aylıq faiz gəlirlərinin 200 manatadək olan hissəsi, habelə Bankda milli valyutada olan "
            "əmanəti 18 ay və daha artıq müddətə yerləşdirildikdə və əmanətin məbləği 18 aydan tez "
            "olmayaraq ödənildikdə hesablanan faiz gəlirlərinin tam hissəsi qanunvericilikdə nəzərdə "
            "tutulmuş müddətə vergidən azaddır."
        ),
        "manual_traps": [
            "Yalnız fiziki şəxs + milli valyutada (manat) əmanət",
            "Aylıq faiz gəlirinin 200 manatadək hissəsi vergidən azaddır",
            "Tam azadolma şərti: 18 ay və daha artıq müddətə yerləşdirilməli VƏ 18 aydan tez ödənilməməli",
        ],
    },
    {
        "source": f"Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 4.45) | {RABITA_URL}",
        "title": "Rabitabank — 30 gün ərzində kreditdən imtina hüququ",
        "text": (
            "4.45. Müştərinin müvafiq Razılaşma üzrə kreditin ona verildiyi gündən 30 (otuz) gün "
            "müddətində hər hansı bir səbəb göstərmədən kreditdən imtina etmək hüququ vardır. Bu "
            "halda, Müştəri kredit üzrə verilmiş pul vəsaitini və həmin pul vəsaitinin verildiyi "
            "gündən qaytarıldığı günədək hesablanan faizləri ödəməlidir. Bu bəndin birinci cümləsində "
            "qeyd edilən hal baş verdikdə Bank Müştəridən, tətbiq edilmişdirsə, dövlət rüsumu və "
            "xidmət haqlarının məbləği istisna olmaqla kompensasiya və ya hər hansı digər ödənişin "
            "edilməsini tələb etmir."
        ),
        "manual_traps": [
            "Müddət: verildiyi gündən 30 gün (səbəb göstərmədən)",
            "Ödənilməli: əsas məbləğ + verildiyi gündən qaytarıldığı günədək hesablanan faizlər",
            "İstisna: dövlət rüsumu və xidmət haqları (tətbiq edilmişdirsə) istisna olmaqla əlavə kompensasiya yoxdur",
        ],
    },
    {
        "source": f"Rabitabank Ümumi Şərtlər (oktyabr 2026, bənd 9.23) | {RABITA_URL}",
        "title": "Rabitabank — Əmanət girovu ilə təmin edilən kredit",
        "text": (
            "9.23. Kredit Müştərinin Bankdakı əmanət hesabı ilə təmin edildikdə, Müştərinin "
            "əmanətinin girov götürülməsi ilə bağlı Bankla girov müqaviləsi bağlanılır və müvafiq "
            "əmanət hesabı bloklaşdırılır. Girovla bağlı tərəflər arasında yaranmış münasibətlər "
            "ayrıca girov müqaviləsi ilə tənzimlənir. Kreditdən istifadəyə görə hesablanmış faizlər "
            "və ya kredit məbləğinin əsas borc hissəsi Bank tərəfindən girov predmeti olan əmanətin "
            "faizləri və əsas məbləğindən silinir."
        ),
        "manual_traps": [
            "Şərt: kredit əmanət hesabı ilə təmin edildikdə",
            "Əmanət hesabı bloklaşdırılır + ayrıca girov müqaviləsi bağlanır",
            "Silinmə mənbəyi: girov qoyulmuş əmanətin faizləri və əsas məbləği",
        ],
    },
    # --- PASHA Bank (5 clauses) ---
    {
        "source": f"PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 12.7) | {PASHA_URL}",
        "title": "PAŞA Bank — Şərtlərin pozulması zamanı faiz dərəcəsinin artırılması",
        "text": (
            "12.7. Müştəri bu müqaviləni imzalamaqla qəbul və təsdiq edir ki, öhdəlik yaradan "
            "müqavilə üzrə müqavilə şərtlərinin pozulmasına görə öhdəlik yaradan müqavilənin faiz "
            "dərəcəsi Bank tərəfindən 5%-ə qədər, həmçinin bu Müqavilədə nəzərdə tutulan hallarda "
            "və qaydada birtərəfli qaydada artırıla bilər. Bu halda və ya hər hansı səbəbdən öhdəlik "
            "yaradan müqavilə üzrə faiz dərəcəsi artırılarsa, Müştəri bu Müqavilə üzrə təminat "
            "verdiyi öhdəlik həcminin müvafiq şəkildə artdığı halda həmin hissədə də öhdəliyini "
            "icra edəcəyinə zəmanət verir."
        ),
        "manual_traps": [
            "5%-ə qədər birtərəfli artırma hüququ (müqavilə şərtləri pozulduqda və ya nəzərdə tutulan hallarda)",
            "Zəmanət: faiz artırılarsa, artan hissəyə də öhdəlik şamil olunur",
        ],
    },
    {
        "source": f"PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 6.9) | {PASHA_URL}",
        "title": "PAŞA Bank — Əmanətlərin Sığortalanması Fondunun kompensasiya valyutası",
        "text": (
            "6.9. Fond kompensasiyanı milli valyutada olan əmanət üzrə manatla, ABŞ dollarında olan "
            "əmanət üzrə ABŞ dollarında, AVRO-da olan əmanət üzrə isə AVRO-da Müştəriyə ödəyir. "
            "Əmanət ABŞ dolları və ya AVRO-da olmadıqda kompensasiya bu valyutaların biri ilə "
            "sığorta hadisəsinin baş verdiyi günə Azərbaycan Respublikası Mərkəzi Bankının müvafiq "
            "valyutalar üzrə müəyyən etdiyi rəsmi məzənnələr əsasında hesablanmış çarpaz məzənnə "
            "üzrə hesablanır və ödənilir. Fond əmanət üzrə faizləri sığorta hadisəsinin baş verdiyi "
            "günə qədər hesablanmış məbləğdə Müştəriyə ödəyir."
        ),
        "manual_traps": [
            "Valyuta qaydası: manat→manat, USD→USD, AVRO→AVRO; digər xarici valyuta→USD və ya AVRO çarpaz məzənnə ilə",
            "Məzənnə tarixi: sığorta hadisəsinin baş verdiyi günə Mərkəzi Bankın rəsmi məzənnəsi",
            "Faiz limiti: yalnız sığorta hadisəsinin baş verdiyi günə qədər hesablanmış məbləğ",
        ],
    },
    {
        "source": f"PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 4.3) | {PASHA_URL}",
        "title": "PAŞA Bank — Müştəri şikayətlərinə baxılma müddəti",
        "text": (
            "4.3. Bank Müştəri tərəfindən şikayətin daxil olduğu tarixdən 7 (yeddi) iş günü "
            "müddətində müraciətə baxır və nəticəsi barədə Müştərini məlumatlandırır. Müraciətə "
            "baxılması bu müddətdə mümkün olmadığı halda həmin müddətdən gec olmayaraq şikayətə "
            "baxılması müddətinin artırılmasının səbəblərini əsaslandırmaqla şikayətə baxılması "
            "müddəti barədə Müştəriyə məlumat verir. Banka şikayətin verilməsi Müştərinin məhkəməyə "
            "şikayət vermək hüququnu məhdudlaşdırmır."
        ),
        "manual_traps": [
            "7 iş günü (təqvim günü deyil!)",
            "Uzatma şərti: 7 iş günündən gec olmayaraq səbəbləri əsaslandırmaqla bildiriş",
            "Hüququn qorunması: məhkəməyə müraciət hüququnu məhdudlaşdırmır",
        ],
    },
    {
        "source": f"PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 12.8) | {PASHA_URL}",
        "title": "PAŞA Bank — Valyuta fərqi zamanı girov vəsaitinin akseptsiz silinməsi",
        "text": (
            "12.8. Müştərinin Bank qarşısında olan öhdəliklərinin icra edilməli olduğu valyuta ilə "
            "girov predmeti olan pul vəsaitinin valyutası fərqləndiyi halda, Bank tərəfindən Girov "
            "predmeti olan pul vəsaitinin akseptsiz qaydada silinməsi (əməliyyatı) Bankın silinmə "
            "gününə olan kommersiya məzənnəsi və qüvvədə olan tariflərinə uyğun şəkildə öhdəliklərinin "
            "icra edilməli olduğu valyutaya mübadilə edilərək həyata keçirilir (Girov predmeti olan "
            "pul vəsaitinə münasibətdə)."
        ),
        "manual_traps": [
            "Şərt: öhdəlik valyutası ilə girov pul vəsaitinin valyutası fərqləndikdə",
            "Akseptsiz (razılıq olmadan) silinmə",
            "Məzənnə: silinmə gününə Bankın kommersiya məzənnəsi (Mərkəzi Bank deyil!) + qüvvədə olan tariflər",
        ],
    },
    {
        "source": f"PAŞA Bank Ümumi Şərtlər (01.10.2026, bənd 2.8) | {PASHA_URL}",
        "title": "PAŞA Bank — PİN kodun 3 dəfə səhv yığılması və bərpa",
        "text": (
            "2.8. Kartın PİN kodu Müştəri tərəfindən 3 (üç) dəfə düzgün yığılmadıqda Kart "
            "bloklaşdırılır. Müştəri Bankla telefon vasitəsi ilə əlaqə saxlayaraq identifikasiya "
            "prosesini uğurla keçməklə, Mobil Bankçılıq xidməti üzrə müraciət edir və ya öz "
            "şəxsiyyətini təsdiq edən sənədlə Banka müraciət etməklə Kartın PİN kodunu bərpa edə "
            "bilər."
        ),
        "manual_traps": [
            "3 dəfə düzgün yığılmadıqda bloklaşdırılır",
            "3 bərpa yolu: telefon (+ identifikasiya), Mobil Bankçılıq, şəxsiyyət sənədi ilə Banka müraciət",
        ],
    },
]

COND_RE = re.compile(
    r"\b(?:əgər|istisna\s+olmaqla|istisna|bir\s+şərtlə\s+ki|o\s+şərtlə\s+ki|şərtilə|halda|hallarda|"
    r"yalnız|heç\s+bir|təxminən|ən\s+geci|ən\s+azı|çox\s+olmamaq|az\s+olmamaq|qadağan|yolverilməz|"
    r"məhdudlaşdırmır|təsir\s+etmir|\w*dək)\b",
    re.IGNORECASE,
)


def clean_input(text: str) -> str:
    text = re.sub(r"\s*\[\d+\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def make_id(domain: str, text: str) -> str:
    return f"{domain}_{hashlib.sha1(text.encode('utf-8')).hexdigest()[:10]}"


def extract_critical_elements(text: str, manual_traps=None) -> dict:
    body = ENUM_PREFIX_RE.sub("", text)
    nums = list(dict.fromkeys(NUMBER_RE.findall(body)))
    low = az_lower(body)
    protected = [name for name, pat in PROTECTED_WORDS.items() if re.search(pat, low)]
    conds = list(dict.fromkeys(m.group(0).lower() for m in COND_RE.finditer(body)))
    attrs = list(dict.fromkeys(m.group(0).lower() for m in ATTR_SRC_RE.finditer(low)))
    return {
        "numbers_dates": nums,
        "protected_words": protected,
        "conditions_qualifiers": conds,
        "attributions": attrs,
        "manual_notes": manual_traps or [],
    }


def main():
    sys.stdout.reconfigure(encoding="utf-8")

    # Load repo sources & existing splits for strict leakage verification
    sources_by_id = {}
    with open(ROOT / "data" / "sources" / "sources.jsonl", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                sources_by_id[r["id"]] = r

    pv0_by_id = {}
    with open(ROOT / "data" / "generated" / "parallel_v0.jsonl", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                r = json.loads(line)
                pv0_by_id[r["id"]] = r

    train_ids = {json.loads(l)["id"] for l in open(ROOT / "data/train/train.jsonl", encoding="utf-8") if l.strip()}
    val_ids = {json.loads(l)["id"] for l in open(ROOT / "data/train/val.jsonl", encoding="utf-8") if l.strip()}
    raw_bank_texts = {
        clean_input(b)
        for b in (ROOT / "data/raw/bank.txt").read_text(encoding="utf-8-sig").split("\n\n")
        if b.strip()
    }

    records = []

    # 1) 20 qanun
    for qid in QANUN_IDS:
        src = sources_by_id.get(qid) or pv0_by_id.get(qid)
        assert src is not None, f"Missing qanun ID: {qid}"
        text = clean_input(src["text"])
        legacy = "law_003" if qid == "qanun_55c3a15bc4" else None
        records.append({
            "id": qid,
            "legacy_id": legacy,
            "domain": "qanun",
            "source": src["source"],
            "title": src.get("title", "Əmək Məcəlləsi m.15" if legacy else ""),
            "src_level": "boyuk",
            "text": text,
            "critical_elements": extract_critical_elements(text),
        })

    # 2) 15 bank
    for item in BANK_ITEMS:
        text = clean_input(item["text"])
        assert text not in raw_bank_texts, f"Bank text overlaps data/raw/bank.txt: {item['title']}"
        bid = make_id("bank", text)
        records.append({
            "id": bid,
            "legacy_id": None,
            "domain": "bank",
            "source": item["source"],
            "title": item["title"],
            "src_level": "boyuk",
            "text": text,
            "critical_elements": extract_critical_elements(text, item["manual_traps"]),
        })

    # 3) 15 xeber
    for xid in XEBER_IDS:
        src = sources_by_id.get(xid) or pv0_by_id.get(xid)
        assert src is not None, f"Missing xeber ID: {xid}"
        text = clean_input(src["text"])
        records.append({
            "id": xid,
            "legacy_id": None,
            "domain": "xeber",
            "source": src["source"],
            "title": src.get("title", ""),
            "src_level": "boyuk",
            "text": text,
            "critical_elements": extract_critical_elements(text),
        })

    # Strict verification: 50 unique, 0 train/val overlap, all qanun/xeber in bucket < 10
    assert len(records) == 50, f"Expected 50 records, got {len(records)}"
    ids = [r["id"] for r in records]
    assert len(set(ids)) == 50, "Duplicate IDs detected!"
    leaked = [i for i in ids if i in train_ids or i in val_ids]
    assert not leaked, f"Train/Val leakage detected: {leaked}"
    for r in records:
        if r["domain"] in ("qanun", "xeber"):
            b = int(hashlib.sha1(("42" + r["id"]).encode("utf-8")).hexdigest(), 16) % 100
            assert b < 10, f"Non-test bucket ({b}) for {r['id']}!"

    out_dir = ROOT / "data" / "benchmark"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Save sources + critical elements
    src_out = out_dir / "benchmark_50_sources.jsonl"
    with open(src_out, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Save ID exclusion list for Yunis/Fatimə
    ids_out = out_dir / "benchmark_50_ids.txt"
    ids_out.write_text("\n".join(ids) + "\n", encoding="utf-8")

    # Save human-readable approval sheet for the 15 banking clauses
    bank_md = out_dir / "bank_15_for_approval.md"
    lines = [
        "# Benchmark 50 — 15 İctimai Bank / Maliyyə Bəndi (Təsdiq üçün)\n",
        "Bütün bəndlər 2026-cı ildə bankların rəsmi saytlarında ictimai dərc olunmuş **Standart / Ümumi Şərtlər** PDF sənədlərindən (`robots.txt` yoxlanılıb) çıxarılıb. Məxfi müştəri sənədi yoxdur və `data/raw/bank.txt` ilə 0 kəsişmə var.\n",
    ]
    for idx, r in enumerate([x for x in records if x["domain"] == "bank"], 1):
        lines.append(f"### {idx}. `{r['id']}` — {r['title']}")
        lines.append(f"- **Mənbə:** {r['source']}")
        lines.append(f"- **Mətn ({len(r['text'].split())} söz):**\n  > {r['text']}")
        lines.append(f"- **Kritik elementlər (tələlər):** " + " · ".join(r["critical_elements"]["manual_notes"]))
        lines.append("")
    bank_md.write_text("\n".join(lines), encoding="utf-8")

    # Generate identity baseline on all 50 benchmark texts
    id_run = ROOT / "runs" / "benchmark_identity"
    id_run.mkdir(parents=True, exist_ok=True)
    with open(id_run / "outputs.jsonl", "w", encoding="utf-8") as f:
        for r in records:
            rec = {
                "id": r["id"],
                "source": r["source"],
                "domain": r["domain"],
                "src_level": "boyuk",
                "text": r["text"],
                "simple": {"usaq": r["text"], "yeniyetme": r["text"], "umumi": r["text"]},
                "model": "identity",
                "prompt_version": "none",
                "verified": False,
                "notes": "baseline: unchanged original text",
            }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
    (id_run / "params.json").write_text(
        json.dumps({"model": "identity", "prompt_version": "none", "texts": 50, "seed": 42}, indent=2),
        encoding="utf-8",
    )

    # Pre-seed existing gemini-3.1-flash-lite (v4) outputs from parallel_v0.jsonl (13/50 ready!)
    gem_run = ROOT / "runs" / "benchmark_gemini-3.1-flash-lite"
    gem_run.mkdir(parents=True, exist_ok=True)
    reused = 0
    with open(gem_run / "outputs.jsonl", "w", encoding="utf-8") as f:
        for r in records:
            if r["id"] in pv0_by_id:
                pv = pv0_by_id[r["id"]]
                rec = {
                    "id": r["id"],
                    "source": r["source"],
                    "domain": r["domain"],
                    "src_level": "boyuk",
                    "text": r["text"],
                    "simple": pv["simple"],
                    "model": pv["model"],
                    "prompt_version": pv["prompt_version"],
                    "temperature": pv.get("temperature", 0.3),
                    "verified": False,
                    "notes": "reused from data/generated/parallel_v0.jsonl (v4)",
                }
                f.write(json.dumps(rec, ensure_ascii=False) + "\n")
                reused += 1
    (gem_run / "params.json").write_text(
        json.dumps(
            {
                "model": "gemini-3.1-flash-lite",
                "prompt_version": "v4",
                "temperature": 0.3,
                "texts_done": reused,
                "texts_target": 50,
                "note": "Initial 13/50 reused from data/generated/parallel_v0.jsonl; remaining 37 to be collected",
            },
            indent=2,
            ensure_ascii=False,
        ),
        encoding="utf-8",
    )

    print("SUCCESS: benchmark_50 built!")
    print("Domains:", dict(Counter(r["domain"] for r in records)))
    print("Avg words:", round(sum(len(r["text"].split()) for r in records) / len(records), 1))
    print("Train/Val overlap: 0/50 (mathematically guaranteed for qanun/xeber via bucket<10; fresh PDFs for bank)")
    print("Reused gemini-3.1-flash-lite (v4) outputs:", f"{reused}/50")
    print("Files written:")
    print("  -", src_out)
    print("  -", ids_out)
    print("  -", bank_md)
    print("  -", id_run / "outputs.jsonl")
    print("  -", gem_run / "outputs.jsonl")


if __name__ == "__main__":
    main()
