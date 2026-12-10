"""AzSimple Hissə 3 — Bütün model çıxışlarını vahid `data/benchmark/benchmark_50.jsonl` faylında birləşdirir.

Plan PDF bölmə 6 çıxışı: `benchmark_50.jsonl (bütün model çıxışları)`.
Hər sətir bir mənbə mətni, onun `critical_elements` siyahısını və `outputs` altında
hər toplanmış modelin (`usaq`, `yeniyetme`, `umumi`) xam çıxışlarını ehtiva edir.

İstifadə:
    python3 src/benchmark/export_benchmark_50.py
"""

import glob
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    sources = [
        json.loads(l)
        for l in open(ROOT / "data/benchmark/benchmark_50_sources.jsonl", encoding="utf-8")
        if l.strip()
    ]

    model_runs = {}
    for p in sorted(Path(x) for x in glob.glob(str(ROOT / "runs/benchmark_*/outputs.jsonl"))):
        tag = p.parent.name.replace("benchmark_", "")
        by_id = {}
        model_name = tag
        for l in open(p, encoding="utf-8"):
            if l.strip():
                r = json.loads(l)
                by_id[r["id"]] = r["simple"]
                if r.get("model"):
                    model_name = r["model"]
        model_runs[tag] = {"model": model_name, "by_id": by_id}

    out_path = ROOT / "data" / "benchmark" / "benchmark_50.jsonl"
    with open(out_path, "w", encoding="utf-8") as f:
        for s in sources:
            rec = {
                "id": s["id"],
                "legacy_id": s.get("legacy_id"),
                "domain": s["domain"],
                "source": s["source"],
                "title": s.get("title", ""),
                "src_level": s.get("src_level", "boyuk"),
                "text": s["text"],
                "critical_elements": s.get("critical_elements", {}),
                "outputs": {},
            }
            for tag, info in model_runs.items():
                if s["id"] in info["by_id"]:
                    rec["outputs"][tag] = {
                        "model": info["model"],
                        "simple": info["by_id"][s["id"]],
                    }
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    print(f"[OK] Yazıldı: {out_path} ({len(sources)} mətn)")
    for tag, info in model_runs.items():
        print(f"  - {tag} ({info['model']}): {len(info['by_id'])}/50 mətn")


if __name__ == "__main__":
    main()
