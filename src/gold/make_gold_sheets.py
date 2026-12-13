"""AzSimple — gold test yoxlaması üçün hər komanda üzvünə ayrıca Excel cədvəli hazırlayır.

Hovuz: Benchmark-50-nin bütün 150 çıxışı (50 mətn × 3 səviyyə, yoxlamadan keçməyənlər də daxil:
gold = düzəldilmiş versiya) + test split-in benchmark olmayan cütləri.
Çıxış: data/gold/to_review/gold_<Ad>.xlsx  (hər birində "Təlimat" və "Yoxlama" vərəqləri)

İstifadə:  python src/gold/make_gold_sheets.py
"""

import json
import random
import sys
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

ROOT = Path(__file__).resolve().parent.parent.parent
sys.stdout.reconfigure(encoding="utf-8")
REVIEWERS = ["Yunis", "Leyla", "Fariz", "Fatime", "Ilahe"]
LEVEL_NAMES = {"usaq": "uşaq", "yeniyetme": "yeniyetmə", "umumi": "ümumi"}
SEED = 42

gen = {}
for line in open(ROOT / "data" / "generated" / "parallel_v0.jsonl", encoding="utf-8"):
    r = json.loads(line)
    gen[r["id"]] = r

bench_ids = [json.loads(l)["id"] for l in open(ROOT / "data" / "benchmark" / "benchmark_50_sources.jsonl", encoding="utf-8")]
bench_set = set(bench_ids)

rows = []
# 1) Benchmark-50: hər 3 səviyyə, xam çıxış
for bid in bench_ids:
    r = gen[bid]
    for key, name in LEVEL_NAMES.items():
        rows.append({"id": bid, "domain": r["domain"], "level": name, "text": r["text"],
                     "model_output": r["simple"][key], "set": "benchmark50"})
# 2) Test split-in qalan cütləri
for line in open(ROOT / "data" / "train" / "test.jsonl", encoding="utf-8"):
    t = json.loads(line)
    if t["id"] not in bench_set:
        rows.append({"id": t["id"], "domain": t["domain"], "level": t["level"], "text": t["text"],
                     "model_output": t["simple"], "set": "test"})

# Eyni mətnin 3 səviyyəsi eyni adama düşsün (kontekst üçün), domenlər bərabər paylansın
groups = {}
for r in rows:
    groups.setdefault(r["id"], []).append(r)
gids = sorted(groups)
random.Random(SEED).shuffle(gids)
gids.sort(key=lambda g: groups[g][0]["domain"])  # domen üzrə, sonra round-robin
assign = {name: [] for name in REVIEWERS}
for i, g in enumerate(gids):
    assign[REVIEWERS[i % len(REVIEWERS)]].extend(groups[g])

GUIDE = [
    "AzSimple — gold test yoxlaması (təxminən 1–2 saat)",
    "",
    "Hər sətirdə: ORİJİNAL mətn, hədəf SƏVİYYƏ və Gemini-nin sadələşdirməsi var.",
    "Sənin işin: 'GOLD' sütunundakı mətni düzgün sadələşdirməyə çevirmək və 4 qiymət vermək.",
    "",
    "GOLD sütunu (əsas iş):",
    " • Mətn artıq yaxşıdırsa — toxunma.",
    " • Səhv varsa — elə orada düzəlt: itən şərti/rəqəmi/istisnanı qaytar, əlavə olunmuş məlumatı sil, səhv izahı düzəlt.",
    " • Sıfırdan yazma; minimal düzəliş et. Sətir sonu üçün Alt+Enter.",
    "",
    "Qiymətlər (Gemini-nin ORİJİNAL çıxışı üçün, sənin düzəlişindən əvvəlki hal):",
    " • Məna (1/0): məna dəyişməyib, məlumat atılmayıb və uydurulmayıb → 1",
    " • Şərt/Rəqəm (1/0): bütün rəqəm, tarix, müddət, şərt, istisna, 'yalnız/heç bir' kimi sözlər yerindədir → 1",
    " • Səviyyə (1/0): mətn hədəf oxucuya uyğundur → 1",
    "     uşaq = 1–4-cü sinif (qısa cümlə, hər termin mötərizədə izah olunur)",
    "     yeniyetmə = 5–9-cu sinif (orta cümlə, əsas terminlər izahla)",
    "     ümumi = böyük oxucu (terminlər qalır, amma aydın üslub)",
    " • Dil (1–5): 5 = təbii ədəbi Azərbaycan dili, 1 = anlaşılmaz / kalka",
    " • Qeyd: istəyə bağlı, qısa (məs. 'istisna itib', 'termin səhv izah olunub')",
    "",
    "Qaydalar: AI aləti ilə yoxlama etmə — bu, insan yoxlamasıdır (məqalədə belə yazılır).",
    "Faylın adını dəyişmə; bitirəndə Yunisə göndər.",
]

out_dir = ROOT / "data" / "gold" / "to_review"
out_dir.mkdir(parents=True, exist_ok=True)
HEAD = ["#", "id", "domen", "səviyyə", "ORİJİNAL", "GEMINI ÇIXIŞI", "GOLD (düzəlt)",
        "Məna (1/0)", "Şərt/Rəqəm (1/0)", "Səviyyə (1/0)", "Dil (1-5)", "Qeyd"]
WIDTH = [5, 18, 8, 11, 60, 60, 60, 9, 11, 10, 8, 25]
fill_gold = PatternFill("solid", fgColor="FFF2CC")
fill_head = PatternFill("solid", fgColor="D9E1F2")

for name, items in assign.items():
    wb = Workbook()
    g = wb.active
    g.title = "Təlimat"
    for i, line in enumerate(GUIDE, 1):
        g.cell(row=i, column=1, value=line)
    g["A1"].font = Font(bold=True, size=13)
    g.column_dimensions["A"].width = 120

    ws = wb.create_sheet("Yoxlama")
    ws.append(HEAD)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.fill = fill_head
        c.alignment = Alignment(wrap_text=True, vertical="center")
    for i, r in enumerate(items, 1):
        ws.append([i, r["id"], r["domain"], r["level"], r["text"], r["model_output"], r["model_output"],
                   None, None, None, None, None])
    for col, w in enumerate(WIDTH, 1):
        ws.column_dimensions[ws.cell(row=1, column=col).column_letter].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
        row[6].fill = fill_gold
    ws.freeze_panes = "E2"
    n = len(items) + 1
    v01 = DataValidation(type="list", formula1='"1,0"', allow_blank=True)
    v15 = DataValidation(type="list", formula1='"1,2,3,4,5"', allow_blank=True)
    ws.add_data_validation(v01)
    ws.add_data_validation(v15)
    v01.add(f"H2:J{n}")
    v15.add(f"K2:K{n}")
    path = out_dir / f"gold_{name}.xlsx"
    wb.save(path)
    doms = {}
    for r in items:
        doms[r["domain"]] = doms.get(r["domain"], 0) + 1
    print(f"{name:7s} {len(items):3d} sətir  {doms}  -> {path.name}")

print("Cəmi:", len(rows), "sətir |", len(groups), "mətn")
