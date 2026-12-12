from datasets import load_dataset

ds = load_dataset("LocalDoc/news_azerbaijan", split="train", streaming=True)

lengths = []
empty = 0
for i, row in enumerate(ds):
    if i == 1000:
        break
    text = row["text"]
    if text is None:
        empty += 1
        continue
    lengths.append(len(text.split()))

print("boş mətn:", empty)
print("mətni olan:", len(lengths))
print("ən qısa:", min(lengths))
print("ən uzun:", max(lengths))
print("orta:", sum(lengths) / len(lengths))
print("30 sözdən qısa:", sum(1 for n in lengths if n < 30))