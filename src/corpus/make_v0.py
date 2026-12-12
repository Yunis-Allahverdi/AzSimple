import json
from datasets import load_dataset

ds = load_dataset("LocalDoc/news_azerbaijan", split="train", streaming=True)
ds = ds.shuffle(seed=42, buffer_size=2000)

kept = 0
with open("data/clean/news_v0.jsonl", "w", encoding="utf-8") as f:
    for i, row in enumerate(ds):
        if i == 5000:
            break
        text = row["text"]
        if text is None:
            continue
        if len(text.split()) < 30:
            continue
        item = {
            "id": "news_" + str(row["id"]),
            "source": "axar.az",
            "domain": "xeber",
            "src_level": "umumi",
            "text": text,
            "verified": False,
             "notes": row["date"],
        }
        f.write(json.dumps(item, ensure_ascii=False) + "\n")
        kept += 1
        if kept % 500 == 0:
            print("hələ işləyir:", kept)

print("saxlanıldı:", kept)