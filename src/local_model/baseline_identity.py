"""Baseline: mətni dəyişmədən saxla + oxunaqlılıq göstəriciləri.

İşlətmək: python src/local_model/baseline_identity.py --data data/pilot_19.jsonl --run runs/baseline_identity
"""
import argparse, json, os
from common import olc, SEVIYYELER

p = argparse.ArgumentParser()
p.add_argument("--data", default="data/pilot_19.jsonl")
p.add_argument("--run", default="runs/baseline_identity")
a = p.parse_args()
os.makedirs(a.run, exist_ok=True)

neticeler = []
with open(a.data, encoding="utf-8") as f, open(f"{a.run}/outputs.jsonl", "w", encoding="utf-8") as out:
    for setir in f:
        q = json.loads(setir)
        q["simple"] = {s: q["text"] for s in SEVIYYELER}
        q["model"] = "identity"
        out.write(json.dumps(q, ensure_ascii=False) + "\n")
        neticeler.append({"id": q["id"], "domain": q["domain"], **olc(q["text"])})

for domen in sorted({n["domain"] for n in neticeler}):
    d = [n for n in neticeler if n["domain"] == domen]
    print(domen, {k: round(sum(n[k] for n in d) / len(d), 2)
                  for k in ["cumle_uzunlugu", "heca_soz", "uzun_soz_faiz"]})
json.dump(neticeler, open(f"{a.run}/metrics.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
