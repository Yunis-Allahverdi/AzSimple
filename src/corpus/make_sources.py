import json
import os

MAX_NEWS_WORDS = 300
BENCH_FILE = "data/benchmark_50_ids.txt"

exclude = set()
if os.path.exists(BENCH_FILE):
    with open(BENCH_FILE, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                exclude.add(line.strip())

counts = {}
excluded = 0
dropped_long = 0

with open("data/clean/sources_v1.jsonl", "w", encoding="utf-8") as fout:
    with open("data/clean/corpus_v1.jsonl", encoding="utf-8") as fin:
        for line in fin:
            item = json.loads(line)
            if item["domain"] != "xeber":
                continue
            if len(item["text"].split()) > MAX_NEWS_WORDS:
                dropped_long += 1
                continue
            if item["id"] in exclude:
                excluded += 1
                continue
            item["doc_id"] = item["id"]
            fout.write(json.dumps(item, ensure_ascii=False) + "\n")
            counts["xeber"] = counts.get("xeber", 0) + 1
    with open("data/clean/chunks_v1.jsonl", encoding="utf-8") as fin:
        for line in fin:
            item = json.loads(line)
            if item["doc_id"] in exclude:
                excluded += 1
                continue
            fout.write(line)
            counts[item["domain"]] = counts.get(item["domain"], 0) + 1

print(counts)
print("cəmi:", sum(counts.values()))
print("uzunluğa görə atılan xəbər:", dropped_long)
print("benchmark üçün kənarda qalan:", excluded)