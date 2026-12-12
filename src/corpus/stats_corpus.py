import json

stats = {}

with open("data/clean/corpus_v1.jsonl", encoding="utf-8") as f:
    for line in f:
        item = json.loads(line)
        d = item["domain"]
        n = len(item["text"].split())
        if d not in stats:
            stats[d] = {"lengths": [], "cond": 0}
        stats[d]["lengths"].append(n)
        if "cond=True" in item["notes"]:
            stats[d]["cond"] += 1

for d, s in stats.items():
    lengths = sorted(s["lengths"])
    count = len(lengths)
    print(d)
    print("  sənəd sayı:", count)
    print("  cəmi söz:", sum(lengths))
    print("  orta:", round(sum(lengths) / count))
    print("  median:", lengths[count // 2])
    print("  ən uzun:", lengths[-1])
    print("  500 sözdən uzun:", sum(1 for n in lengths if n > 500))
    print("  cond=True:", s["cond"])