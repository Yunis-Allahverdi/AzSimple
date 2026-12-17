import json
import os
import random

TARGET = 250
MIN_TAIL = 80
MAX_MERGED = 300
MAX_CHUNKS = 5
BENCH_FILE = "data/benchmark_50_ids.txt"
COND_WORDS = ["yalnız", "istisna olmaqla", "əgər"]


def chunk_text(text):
    lines = [x.strip() for x in text.split("\n") if x.strip()]
    chunks = []
    current = []
    current_words = 0
    for line in lines:
        n = len(line.split())
        if current and current_words + n > TARGET:
            chunks.append(current)
            current = []
            current_words = 0
        current.append(line)
        current_words += n
    if current:
        chunks.append(current)
    texts = ["\n".join(c) for c in chunks]
    if len(texts) >= 2:
        last = len(texts[-1].split())
        prev = len(texts[-2].split())
        if last < MIN_TAIL and prev + last <= MAX_MERGED:
            texts[-2] = texts[-2] + "\n" + texts[-1]
            texts.pop()
    return texts


exclude = set()
if os.path.exists(BENCH_FILE):
    with open(BENCH_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                exclude.add(line.strip())

docs = 0
excluded = 0
skipped_len = 0
skipped_stamp = 0
written = 0

with open("data/clean/corpus_v1.jsonl", encoding="utf-8") as fin, \
     open("data/clean/chunks_v1.jsonl", "w", encoding="utf-8") as fout:
    for line in fin:
        item = json.loads(line)
        if item["domain"] == "xeber":
            continue
        if item["id"] in exclude:
            excluded += 1
            continue
        docs += 1
        good = []
        """for num, c in enumerate(chunk_text(item["text"]), start=1):
            n = len(c.split())
            if n < 50 or n > 300:
                skipped_len += 1
            else:
                good.append((num, c))"""###
        for num, c in enumerate(chunk_text(item["text"]), start=1):
            n = len(c.split())
            if "____" in c or "Qeydiyyat №" in c:
                skipped_stamp += 1
            elif n < 50 or n > 300:
                skipped_len += 1
            else:
                good.append((num, c))
        if len(good) > MAX_CHUNKS:
            rng = random.Random(item["id"])
            good = sorted(rng.sample(good, MAX_CHUNKS))
        for num, c in good:
            has_cond = any(w in c.lower() for w in COND_WORDS)
            new = {
                "id": item["id"] + "_p" + str(num),
                "doc_id": item["id"],
                "source": item["source"],
                "domain": item["domain"],
                "src_level": item["src_level"],
                "text": c,
                "verified": False,
                "notes": "words=" + str(len(c.split())) + "; cond=" + str(has_cond),
            }
            fout.write(json.dumps(new, ensure_ascii=False) + "\n")
            written += 1

print("sənəd:", docs)
print("benchmark üçün kənarda qalan sənəd:", excluded)
print("uzunluğa görə atılan hissə:", skipped_len)
print("yazılan hissə:", written)
print("imza/qeydiyyat izinə görə atılan hissə:", skipped_stamp)