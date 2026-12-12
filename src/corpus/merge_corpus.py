import json

finance_ids = set()
with open("data/clean/finance_selected.jsonl", encoding="utf-8") as f:
    for line in f:
        finance_ids.add(json.loads(line)["id"])

counts = {}
total = 0

with open("data/clean/corpus_v1.jsonl", "w", encoding="utf-8") as fout:
    for path in ["data/clean/news_v1.jsonl", "data/clean/law_v1.jsonl"]:
        with open(path, encoding="utf-8") as fin:
            for line in fin:
                item = json.loads(line)
                if item["id"] in finance_ids:
                    item["domain"] = "bank_maliyye"
                fout.write(json.dumps(item, ensure_ascii=False) + "\n")
                counts[item["domain"]] = counts.get(item["domain"], 0) + 1
                total += 1

print(counts)
print("cəmi:", total)