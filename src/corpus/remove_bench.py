import json, re

def read(p):
    with open(p, encoding="utf-8") as f:
        return [json.loads(line) for line in f]

def shingles(text, n=5):
    w = re.findall(r"\w+", text.lower())
    return {tuple(w[i:i+n]) for i in range(max(1, len(w) - n + 1))}

bench = read(r"data\benchmark\benchmark_50_sources.jsonl")
rows = read(r"data\clean\sources_v1.jsonl")

docs = {}
for r in rows:
    docs.setdefault(r["doc_id"], []).append(r["text"])
doc_sh = {d: shingles(" ".join(t)) for d, t in docs.items()}

bad = set()
found = 0
for b in bench:
    bs = shingles(b["text"])
    hits = {d for d, s in doc_sh.items() if len(bs & s) / min(len(bs), len(s)) >= 0.5}
    if hits:
        found += 1
        print(b["id"], len(hits))
    bad |= hits

clean = [r for r in rows if r["doc_id"] not in bad]

with open(r"data\clean\sources_v2.jsonl", "w", encoding="utf-8") as f:
    for r in clean:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

print("tapilan benchmark:", found)
print("silinen sened:", len(bad))
print("silinen metn:", len(rows) - len(clean))
print("qalan metn:", len(clean))