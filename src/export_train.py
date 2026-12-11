"""AzSimple — generasiya olunmuş paralel datanı öyrətmə formatına çevirir (Hissə 2 -> Hissə 5).

Giriş:  data/generated/parallel_v0.jsonl  (hər sətir: bir mənbə + 3 səviyyə, nested)
Çıxış:  data/train/{train,val,test}.jsonl (hər sətir: bir səviyyə, train_lora.py formatı)
        {"id", "domain", "level", "text", "simple"}

Qaydalar:
- Ciddi səhvi olan səviyyə atılır: itən rəqəm, itən qorunan söz, format səs-küyü, istinad itkisi.
- Uzun cümlə atılmır, yalnız sayılır (yumşaq yoxlama).
- Split MƏNBƏ id-sinə görədir: bir paraqrafın 3 səviyyəsi eyni hissəyə düşür (leakage yoxdur).
- Split deterministikdir: sha1(seed + id) -> 0..99.

İstifadə:
    python src/export_train.py
    python src/export_train.py --inp data/generated/parallel_v0.jsonl --val 10 --test 10
"""

import argparse
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from checks import check_level

ROOT = Path(__file__).resolve().parent.parent
LEVEL_NAMES = {"usaq": "uşaq", "yeniyetme": "yeniyetmə", "umumi": "ümumi"}
# "heç bir" gücləndiricidir: inkar feildə qalırsa məna dəyişmir (pilotda 4/4 hal belə idi)
SOFT_WORDS = {"heç bir"}

sys.stdout.reconfigure(encoding="utf-8")
parser = argparse.ArgumentParser()
parser.add_argument("--inp", default=str(ROOT / "data" / "generated" / "parallel_v0.jsonl"))
parser.add_argument("--out", default=str(ROOT / "data" / "train"))
parser.add_argument("--val", type=int, default=10, help="val faizi")
parser.add_argument("--test", type=int, default=10, help="test faizi")
parser.add_argument("--seed", default="42")
parser.add_argument("--domains", default="qanun,bank,xeber")
# sintetik test mətnləri datasetə girmir (prompt reqressiya testləri üçündür)
EXCLUDE_SOURCES = {"xeber.txt"}
args = parser.parse_args()

allowed_domains = set(args.domains.split(","))

# Benchmark-50 mətnləri (Hissə 3) HƏMİŞƏ test-ə düşür: train/val-a sızmasın
BENCH_IDS = set()
bench_path = ROOT / "data" / "benchmark" / "benchmark_50_ids.txt"
if bench_path.exists():
    BENCH_IDS = {x.strip() for x in bench_path.read_text(encoding="utf-8").split() if x.strip()}
print("Benchmark id-ləri (məcburi test):", len(BENCH_IDS))
out_dir = Path(args.out)
out_dir.mkdir(parents=True, exist_ok=True)

rows = {"train": [], "val": [], "test": []}
dropped = Counter()
soft = Counter()
sources = Counter()

for line in open(args.inp, encoding="utf-8"):
    if not line.strip():
        continue
    rec = json.loads(line)
    if rec.get("source") in EXCLUDE_SOURCES:
        dropped["sintetik"] += 3
        continue
    if rec["domain"] not in allowed_domains:
        dropped["domain:" + rec["domain"]] += 3
        continue

    # mənbəyə görə split
    bucket = int(hashlib.sha1((args.seed + rec["id"]).encode("utf-8")).hexdigest(), 16) % 100
    if rec["id"] in BENCH_IDS or bucket < args.test:
        split = "test"
    elif bucket < args.test + args.val:
        split = "val"
    else:
        split = "train"
    sources[split] += 1

    for level, name in LEVEL_NAMES.items():
        simple = rec["simple"].get(level, "").strip()
        c = check_level(rec["text"], simple, level) if simple else None  # yoxlama hər dəfə yenidən (checks.py düzəlişləri köhnə qeydlərə də tətbiq olunur)
        if not simple:
            dropped["boş"] += 1
            continue
        if c is not None:
            if c["missing_numbers"]:
                dropped["rəqəm"] += 1
                continue
            hard_words = [w for w in c["missing_words"] if w not in SOFT_WORDS]
            if hard_words:
                dropped["qorunan söz"] += 1
                continue
            if c["missing_words"]:
                soft["heç bir (saxlanıldı)"] += 1
            if c.get("added_words"):
                dropped["əlavə söz"] += 1
                continue
            if c["format_noise"]:
                dropped["format"] += 1
                continue
            if not c["attribution_ok"]:
                dropped["istinad"] += 1
                continue
            if c["long_sentences"]:
                soft["uzun cümlə (saxlanıldı)"] += 1
        rows[split].append({"id": rec["id"], "domain": rec["domain"], "level": name,
                            "text": rec["text"], "simple": simple})

for split, items in rows.items():
    with open(out_dir / f"{split}.jsonl", "w", encoding="utf-8") as f:
        for r in items:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

total = sum(len(v) for v in rows.values())
print("Mənbə paraqrafları:", dict(sources))
print("Cütlər:", {k: len(v) for k, v in rows.items()}, "| cəmi:", total)
print("Səviyyələr:", dict(Counter(r["level"] for v in rows.values() for r in v)))
print("Atılan:", dict(dropped) if dropped else "yoxdur")
print("Yumşaq:", dict(soft) if soft else "yoxdur")
print("Yazıldı ->", out_dir)
