import json
from datasets import load_dataset

ds = load_dataset("allmalab/eqanun", split="train", streaming=True)

skip_words = ["təyin edilməsi", "təltif edilməsi", "azad edilməsi", "dəyişiklik"]
cond_words = ["yalnız", "istisna olmaqla", "əgər"]

kept = 0
with_cond = 0

with open("data/clean/law_v1.jsonl", "w", encoding="utf-8") as f:
    for i, row in enumerate(ds):
        if i == 3000:
            break
        text = row["text"]
        title = text[:300].lower()
        if any(w in title for w in skip_words):
            continue
        n_words = len(text.split())
        if n_words < 150:
            continue
        has_cond = any(w in text.lower() for w in cond_words)
        item = {
            "id": "law_" + str(row["id"]),
            "source": "e-qanun.az",
            "domain": "qanun",
            "src_level": "umumi",
            "text": text,
            "verified": False,
            "notes": "words=" + str(n_words) + "; cond=" + str(has_cond),
        }
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
        kept += 1
        if has_cond:
            with_cond += 1

print("saxlanıldı:", kept)
print("şərt sözü olan:", with_cond)