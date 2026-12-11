# AzSimple Benchmark-50 — Data Mənbələri və Lisenziya Kartı (Data Provenance)

> **Tarix:** 2026-12-09 (təsdiq və yeniləmə: 2026-12-11) · **Məsul:** İlahə (Hissə 3)  
> **Sızma (Leakage) zəmanəti:** `0/50` mətn `data/train/train.jsonl` və ya `val.jsonl` daxilində deyil.  
> **Məxfilik və Etika:** Heç bir məxfi müştəri müqaviləsi və ya istifadə şərtlərini pozan scraping istifadə olunmayıb; bütün mənbələr ictimai açıq sənədlərdir.

---

## 1. Bank / Maliyyə Domeni (15 real 2026 bəndi)

Bütün 15 bank bəndi Azərbaycanın 3 aparıcı bankının rəsmi saytlarında ictimai dərc olunmuş **Fiziki şəxslərə bank xidmətlərinin göstərilməsinə dair Standart / Ümumi Şərtlər** PDF sənədlərindən götürülüb (`data/raw/bank.txt`-dəki 4 Unibank bəndi ilə 0 kəsişmə).

| Bank | Rəsmi Sənəd Adı | Sənəd Tarixi | Rəsmi İctimai PDF Linki | `robots.txt` Yoxlaması | Seçilmiş Bəndlər (5 ədəd / bank) |
|---|---|---|---|---|---|
| **ABB** (Azərbaycan Beynəlxalq Bankı) | Fiziki şəxslərə bank xidmətlərinin göstərilməsinə dair Standart Şərtlər | **17.09.2026** | `https://cdn.abb-bank.az/fiziki_s_xsl_r_standart_s_rtl_r_17_09_2026_8a24a43d80.pdf` | İcazəli (`200 OK`, `Disallow:` boş; 09.12.2026) | `27.16`, `21.1.10`, `21.1.5`, `21.1.6`, `27.18` |
| **Rabitabank** | Fiziki şəxslərə bank xidmətlərinin göstərilməsinə dair Ümumi Şərtlər | **Oktyabr 2026** | `https://www.rabitabank.com/storage/pages/79/fiziki-sexslere-bank-xidmetlerinin-gosterilmesine-dair-us-okt-2026-0-1.pdf` | İcazəli (`200 OK`, `Crawl-delay: 30`; 09.12.2026) | `11.8.4`, `8.6.22`, `12.13`, `4.45`, `9.23` |
| **PAŞA Bank** | Fiziki şəxslərə bank xidmətlərinin göstərilməsinə dair Ümumi Şərtlər (Bilingual v1.1.8) | **01.10.2026** | `https://www.pashabank.az/storage/uploaded_files/Wusk/gsa-for-personal-banking-bilingual-ver-1-1-8-01-10-2026-02.pdf` | İcazəli (`200 OK`, `Allow: /`; 09.12.2026) | `12.7`, `6.9`, `4.3`, `12.8`, `2.8` |

*Tam mətnlər və hər bəndin kritik tələləri:* `data/benchmark/bank_15_for_approval.md` və `data/benchmark/benchmark_50_sources.jsonl` (`source` sahəsində hər bəndin linki və tarixi saxlanılır).

---

## 2. Qanunvericilik (20 bənd) və Xəbər (15 abzas) Domenləri

Bütün 35 qanun və xəbər mətni Hissə 2-nin `data/sources/sources.jsonl` (və `data/train/test.jsonl`) fayllarında **`sha1("42" + id) % 100 < 10`** (yalnız `test` split) qrupundan seçilib:

| Domen | Say | Mənbə Dataseti | Lisenziya | Qeyd |
|---|---:|---|---|---|
| **Qanun (`qanun`)** | 20 | `LocalDoc/azerbaijan_legislation` (19 bənd) + `e-qanun.az` Əmək Məcəlləsi m.15 (`qanun_55c3a15bc4`, 1 bənd) | Apache-2.0 / İctimai qanunvericilik | Hamısı `bucket < 10`; 5-i `parallel_v0.jsonl`-da mövcuddur (`test` split) |
| **Xəbər (`xeber`)** | 15 | `LocalDoc/news_azerbaijan` (`axar.az`) | CC-BY-NC-4.0 (qeyri-kommersiya) | Hamısı `bucket < 10`; sintetik `data/raw/xeber.txt` daxil edilməyib; 8-i `parallel_v0.jsonl`-da mövcuddur (`test` split) |

---

## 3. Pilot-19 (Hissə 5 Açıq Zero-Shot Müqayisəsi)
- 15 qanun bəndi (`e-qanun.az`, Əmək Məcəlləsi m.15–16, `data/raw/qanun.txt`) + 4 bank bəndi (Unibank, *Fiziki şəxslərə pul vəsaitlərinin girovu üzrə kreditin verilməsinə dair Standart Şərtlər*, 21.12.2023, bənd 5.1–5.4, `data/raw/bank.txt`).
- `src/benchmark/normalize_pilot.py` ilə SHA1 ID xəritəsinə çevrilib (`data/benchmark/pilot19_id_map.json`) və mənbə mətndəki `[57]–[65]` istinad nişanları təmizlənib (LLM çıxışları dəyişdirilməyib).
