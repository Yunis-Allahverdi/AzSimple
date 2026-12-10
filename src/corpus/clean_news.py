import json
import re

prefix = re.compile(r'"?Axar\.az"?\s+xəbər verir ki,\s*')
start_prefix = re.compile(r'(?:^|(?<=[.!?]\s))"?Axar\.az"?\s+xəbər verir ki,\s*(\w)')
unquoted = re.compile(r'(?<!["“«])Axar\.az', re.IGNORECASE)


def az_upper_first(ch):
    if ch == "i":
        return "İ"
    return ch.upper()


kept = 0
with open("data/clean/news_v0.jsonl", encoding="utf-8") as fin, \
     open("data/clean/news_v1.jsonl", "w", encoding="utf-8") as fout:
    for line in fin:
        item = json.loads(line)
        text = item["text"]
        text = start_prefix.sub(lambda m: az_upper_first(m.group(1)), text)
        text = prefix.sub("", text)
        sentences = re.split(r'(?<=[.!?])\s+', text)
        sentences = [s for s in sentences if not unquoted.search(s)]
        text = " ".join(sentences)
        if len(text.split()) < 30:
            continue
        item["text"] = text
        fout.write(json.dumps(item, ensure_ascii=False) + "\n")
        kept += 1

print("saxlanıldı:", kept)
