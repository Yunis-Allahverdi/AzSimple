import json

keep = [
    "law_19071", "law_24023", "law_50093", "law_25966", "law_16924",
    "law_3353", "law_7500", "law_3786", "law_2475", "law_25173",
    "law_38802", "law_36789", "law_26875", "law_201", "law_24025",
    "law_18691", "law_16139", "law_10170", "law_14999", "law_25080",
]

kept = 0
with open("data/clean/finance_pool.jsonl", encoding="utf-8") as fin, \
     open("data/clean/finance_selected.jsonl", "w", encoding="utf-8") as fout:
    for line in fin:
        item = json.loads(line)
        if item["id"] in keep:
            fout.write(line)
            kept += 1

print("seçildi:", kept)