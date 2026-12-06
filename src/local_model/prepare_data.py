"""qanun.txt və bank.txt -> ortaq JSONL formatı (bir abzas = bir mətn).

İşlətmək: python src/local_model/prepare_data.py --raw data/raw --out data/pilot_19.jsonl
"""
import argparse, json, os

p = argparse.ArgumentParser()
p.add_argument("--raw", default="data/raw")
p.add_argument("--out", default="data/pilot_19.jsonl")
a = p.parse_args()

qeydler = []
for domen, qisa in {"qanun": "law", "bank": "bank"}.items():
    metn = open(os.path.join(a.raw, f"{domen}.txt"), encoding="utf-8").read()
    abzaslar = [x.strip() for x in metn.split("\n\n") if x.strip()]
    for i, abzas in enumerate(abzaslar, start=1):
        qeydler.append({
            "id": f"{qisa}_{i:03d}", "source": f"data/raw/{domen}.txt", "domain": domen,
            "src_level": "boyuk", "text": abzas,
            "simple": {"usaq": "", "yeniyetme": "", "umumi": ""},
            "model": "", "prompt_version": "v4", "verified": False, "notes": "",
        })

os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
with open(a.out, "w", encoding="utf-8") as f:
    for q in qeydler:
        f.write(json.dumps(q, ensure_ascii=False) + "\n")
print("Yazıldı:", len(qeydler), "mətn ->", a.out)
