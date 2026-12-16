"""Doldurulmuş gold cədvəllərini birləşdirir.

Giriş:  data/gold/filled/gold_<Ad>.xlsx  (komandadan qayıdan fayllar)
Çıxış:  data/gold/gold.jsonl  — {id, domain, level, text, simple(=gold), model_output, edited, scores, annotator, set}
        Ekrana: doldurulma faizi, düzəliş faizi, orta qiymətlər (məqalə üçün)

İstifadə:  python src/gold/merge_gold.py
"""

import json
import sys
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent.parent.parent
sys.stdout.reconfigure(encoding="utf-8")
in_dir = ROOT / "data" / "gold" / "filled"
bench = {json.loads(l)["id"] for l in open(ROOT / "data" / "benchmark" / "benchmark_50_sources.jsonl", encoding="utf-8")}

out, missing, skipped = [], 0, 0
for path in sorted(in_dir.glob("gold_*.xlsx")):
    who = path.stem.replace("gold_", "")
    ws = load_workbook(path, read_only=True)["Yoxlama"]
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or row[1] is None:
            continue
        _, rid, dom, lvl, text, model_out, gold, mena, sert, sev, dil, qeyd = (list(row) + [None] * 12)[:12]
        scores = {"mena": mena, "sert_reqem": sert, "seviyye": sev, "dil": dil}
        if all(v in (None, "") for v in scores.values()) and not (gold or "").strip():
            skipped += 1  # yoxlanılmayıb: Gemini çıxışını gold kimi götürmə
            continue
        if any(v in (None, "") for v in scores.values()):
            missing += 1
        gold = (gold or "").strip() or (model_out or "").strip()
        out.append({"id": rid, "domain": dom, "level": lvl, "text": text, "simple": gold,
                    "model_output": model_out, "edited": gold.strip() != (model_out or "").strip(),
                    "scores": scores, "note": qeyd, "annotator": who,
                    "set": "benchmark50" if rid in bench else "test"})
    print(f"{who:7s} oxundu")

dst = ROOT / "data" / "gold" / "gold.jsonl"
with open(dst, "w", encoding="utf-8") as f:
    for r in out:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")

n = len(out)
print(f"\nCəmi: {n} sətir | qiyməti tam olmayan: {missing} | doldurulmayıb (atıldı): {skipped}")
print(f"Benchmark-50: {sum(r['set'] == 'benchmark50' for r in out)} sətir, {len({r['id'] for r in out if r['set'] == 'benchmark50'})}/{len(bench)} mətn")
for who in sorted({r["annotator"] for r in out}):
    rs = [r for r in out if r["annotator"] == who]
    print(f"  {who:7s} n={len(rs):3d} düzəliş={sum(r['edited'] for r in rs):3d}", end="")
    for k in ["mena", "sert_reqem", "seviyye", "dil"]:
        v = [float(r["scores"][k]) for r in rs if r["scores"][k] not in (None, "")]
        print(f" {k}={sum(v) / len(v):.2f}" if v else f" {k}=-", end="")
    print()
if n:
    print(f"Düzəliş edilən (GOLD ≠ Gemini): {sum(r['edited'] for r in out)} ({100 * sum(r['edited'] for r in out) / n:.1f}%)")
    for k in ["mena", "sert_reqem", "seviyye", "dil"]:
        vals = [float(r["scores"][k]) for r in out if r["scores"][k] not in (None, "")]
        if vals:
            print(f"  {k:10s} orta = {sum(vals) / len(vals):.2f}  (n={len(vals)})")
print("Yazıldı ->", dst)
