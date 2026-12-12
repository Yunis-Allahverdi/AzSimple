import json

words = ["bank", "kredit", "sığorta", "valyuta", "borc"]

found = 0
len_ok = 0
cond_ok = 0
clean_ok = 0

with open("data/clean/law_v1.jsonl", encoding="utf-8") as fin, \
     open("data/clean/finance_pool.jsonl", "w", encoding="utf-8") as fout:
    for line in fin:
        item = json.loads(line)
        text = item["text"]
        title = text[:300].lower()
        if not any(w in title for w in words):
            continue
        found += 1
        n_words = len(text.split())
        if n_words < 150 or n_words > 1500:
            continue
        len_ok += 1
        
        tokens = text.split()[:200]
        single = sum(1 for t in tokens if t.isalpha() and len(t) == 1)
        if single / len(tokens) > 0.05:
            continue
        clean_ok += 1
        item["domain"] = "bank_maliyye"
        fout.write(json.dumps(item, ensure_ascii=False) + "\n")
        print(item["id"], "|", n_words, "|", text[:90].replace("\n", " "))

print("başlıqda bank sözü:", found)
print("uzunluq uyğun:", len_ok)
print("təmiz (yazılan):", clean_ok)