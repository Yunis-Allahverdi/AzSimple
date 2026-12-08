"""AzSimple — generasiya üçün mənbə bəndləri hazırlayır (Hugging Face datasetlərindən).

Mənbələr:
  qanun  — LocalDoc/azerbaijan_legislation (apache-2.0). Sətirlər cümlədir -> nömrəli bəndlərə yığılır.
  xeber  — LocalDoc/news_azerbaijan (cc-by-nc-4.0, mənbə: axar.az). Məqalə -> abzaslar.

Çıxış: data/sources/sources.jsonl  — hər sətir {id, domain, source, title, text}
  id generate.py ilə eyni sxemdədir: {domain}_{sha1(text)[:10]}
  Sıra qarışdırılıb (seed 42), domenlər növbələşir: generate.py --limit ilə hansı hissə işlənsə də balanslı olur.

Quraşdırma:  pip install datasets
İstifadə:    python src/build_sources.py
             python src/build_sources.py --n_qanun 600 --n_xeber 400
"""

import argparse
import hashlib
import json
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

from datasets import load_dataset

ROOT = Path(__file__).resolve().parent.parent
sys.stdout.reconfigure(encoding="utf-8")

parser = argparse.ArgumentParser()
parser.add_argument("--n_qanun", type=int, default=600)
parser.add_argument("--n_xeber", type=int, default=400)
parser.add_argument("--min_words", type=int, default=25)
parser.add_argument("--max_words", type=int, default=110)
parser.add_argument("--per_law", type=int, default=2, help="bir qanundan ən çox neçə bənd")
parser.add_argument("--news_scan", type=int, default=120000, help="xəbər datasetindən neçə məqaləyə baxılsın")
parser.add_argument("--seed", type=int, default=42)
parser.add_argument("--out", default=str(ROOT / "data" / "sources" / "sources.jsonl"))
args = parser.parse_args()
rng = random.Random(args.seed)


def clean(text):
    text = re.sub(r"\s*\[\d+\]", "", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def n_words(text):
    return len(re.findall(r"\w+", text))


def make_id(domain, text):
    return f"{domain}_{hashlib.sha1(text.encode('utf-8')).hexdigest()[:10]}"


AZ_LETTERS = re.compile(r"[əğıöşüçƏĞİÖŞÜÇ]")


def good_length(text):
    w = n_words(text)
    return args.min_words <= w <= args.max_words


# ---------------- 1) Qanunvericilik ----------------
print("Qanunvericilik yüklənir (LocalDoc/azerbaijan_legislation, ~180 MB)...")
leg = load_dataset("LocalDoc/azerbaijan_legislation", split="train")
print("Sətir:", len(leg))

ARTICLE_RE = re.compile(r"^Maddə\s+\d+")                 # "Maddə 15. ..." — başlıq
CLAUSE_RE = re.compile(r"^\d+(\.\d+)*\.\s")              # "1. ", "15.2. " — yeni bənd
AMEND_TITLE_RE = re.compile(r"dəyişiklik|əlavələr edilməsi|qüvvədən düşmüş", re.IGNORECASE)
AMEND_TEXT_RE = re.compile(r"sözləri ilə əvəz edilsin|sözləri çıxarılsın|əlavə edilsin|redaksiyada verilsin|ləğv edilsin")
# Sərəncam/fərman şablonu: imzalar, dərc istinadları, "təsdiq edilsin", "həll etsin" — sadələşdirmə üçün mənasızdır
DECREE_RE = re.compile(
    r"ƏLİYEV|Bakı şəhəri,|Qanunvericilik Toplusu|qəzeti|nömrəli|Prezidenti|imzala|"
    r"(təsdiq edilsin|tapşırılsın|həll etsin|etsin|edilsin|verilsin|tanınsın|qüvvəyə minir)\b"
)
# Vətəndaş üçün qayda bildirən bənd: hüquq, vəzifə, qadağa, şərt, müddət, məbləğ
RULE_RE = re.compile(
    r"hüququ|hüquqları|vəzifə|qadağan|malıdır|məlidir|bilməz|bilər|halda|hallarda|istisna|"
    r"yalnız|müddət|ərzində|məsuliyyət|ödəni|tələb|icazə|cərimə|manat"
)

laws = defaultdict(list)   # doc id -> bəndlər
titles = {}
skipped = Counter()
cur_doc, cur = None, []


def flush():
    if cur_doc is not None and cur:
        laws[cur_doc].append(clean(" ".join(cur)))


for row in leg:
    doc, title, sent = row["id"], row["title"] or "", (row["text"] or "").strip()
    if doc != cur_doc:
        flush()
        cur_doc, cur = doc, []
        titles[doc] = title
    if not sent:
        continue
    if ARTICLE_RE.match(sent):          # maddə başlığı bəndə daxil edilmir
        flush()
        cur = []
        continue
    if CLAUSE_RE.match(sent):
        flush()
        cur = [sent]
    else:
        cur.append(sent)
flush()

qanun_pool = []
for doc, clauses in laws.items():
    if AMEND_TITLE_RE.search(titles.get(doc, "")):
        skipped["dəyişiklik qanunu"] += len(clauses)
        continue
    ok = []
    for c in clauses:
        if not good_length(c):
            skipped["uzunluq"] += 1
        elif AMEND_TEXT_RE.search(c):
            skipped["dəyişiklik mətni"] += 1
        elif DECREE_RE.search(c):
            skipped["sərəncam şablonu"] += 1
        elif not RULE_RE.search(c):
            skipped["qayda yoxdur"] += 1
        elif not AZ_LETTERS.search(c):
            skipped["AZ hərfi yox"] += 1
        else:
            ok.append(c)
    rng.shuffle(ok)
    for c in ok[: args.per_law]:
        qanun_pool.append({"domain": "qanun", "source": f"LocalDoc/azerbaijan_legislation#{doc}",
                           "title": titles.get(doc, ""), "text": c})

print(f"Qanun: {len(laws)} sənəd, uyğun bənd: {len(qanun_pool)} | atılan: {dict(skipped)}")
rng.shuffle(qanun_pool)
qanun = qanun_pool[: args.n_qanun]

# ---------------- 2) Xəbərlər ----------------
print(f"Xəbərlər oxunur (LocalDoc/news_azerbaijan, ilk {args.news_scan} məqalə, streaming)...")
news = load_dataset("LocalDoc/news_azerbaijan", split="train", streaming=True)
NOISE_RE = re.compile(r"https?://|www\.|foto|video|reklam|abunə ol|@|©", re.IGNORECASE)
xeber_pool = []
seen_articles = 0
for row in news:
    seen_articles += 1
    if seen_articles > args.news_scan:
        break
    body = row.get("text") or ""
    if body == "null":
        continue
    paras = [clean(p) for p in re.split(r"\n+", body)]
    paras = [p for p in paras if good_length(p) and not NOISE_RE.search(p) and AZ_LETTERS.search(p)]
    if paras:
        p = rng.choice(paras)            # bir məqalədən bir abzas
        xeber_pool.append({"domain": "xeber", "source": f"LocalDoc/news_azerbaijan#{row['id']}",
                           "title": row.get("title") or "", "text": p})
print(f"Xəbər: {seen_articles - 1} məqaləyə baxıldı, uyğun abzas: {len(xeber_pool)}")
rng.shuffle(xeber_pool)
xeber = xeber_pool[: args.n_xeber]

# ---------------- 3) Dedup, qarışdırma, yazma ----------------
existing = set()
for name in ["qanun.txt", "bank.txt"]:
    path = ROOT / "data" / "raw" / name
    if path.exists():
        for block in re.split(r"\n\s*\n", path.read_text(encoding="utf-8-sig")):
            if block.strip():
                existing.add(clean(block))

items, seen = [], set()
# domenləri növbələşdir: q, q, x, q, q, x ... (təxminən nisbətə görə)
qi, xi = iter(qanun), iter(xeber)
ratio = len(qanun) / max(len(xeber), 1)
acc = 0.0
while True:
    acc += ratio
    batch = []
    while acc >= 1:
        batch.append(next(qi, None))
        acc -= 1
    batch.append(next(xi, None))
    batch = [b for b in batch if b is not None]
    if not batch:
        break
    for rec in batch:
        if rec["text"] in existing or rec["text"] in seen:
            continue
        seen.add(rec["text"])
        rec = {"id": make_id(rec["domain"], rec["text"]), **rec}
        items.append(rec)

out = Path(args.out)
out.parent.mkdir(parents=True, exist_ok=True)
with open(out, "w", encoding="utf-8") as f:
    for rec in items:
        f.write(json.dumps(rec, ensure_ascii=False) + "\n")

print("Domenlər:", dict(Counter(r["domain"] for r in items)))
print("Orta söz sayı:", round(sum(n_words(r["text"]) for r in items) / max(len(items), 1), 1))
print("İlk 6 domen sırası:", [r["domain"] for r in items[:6]])
print("Yazıldı:", len(items), "->", out)
print("\nNümunə:")
for r in items[:2]:
    print(" -", r["id"], "|", r["title"][:60], "|", r["text"][:160], "...")
