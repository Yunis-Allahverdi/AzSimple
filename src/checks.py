"""AzSimple — sadələşdirilmiş mətnlər üçün avtomatik qayda yoxlaması.

generate.py hər bənddən sonra check_item() çağırır.
Ayrıca işlətmək üçün:
    python src/checks.py data/generated/parallel_v0.jsonl
"""

import json
import os
import re
import sys

LEVELS = ["usaq", "yeniyetme", "umumi"]

# Səviyyə üzrə maksimum cümlə uzunluğu (söz)
MAX_SENT_WORDS = {"usaq": 12, "yeniyetme": 18, "umumi": 25}

# Qorunan sözlər: orijinalda varsa, çıxışda da olmalıdır (ad -> regex)
PROTECTED_WORDS = {
    "yalnız": r"yalnız",
    "təxminən": r"təxminən",
    "heç bir": r"heç bir",
    "istisna": r"istisna",
    "-dək": r"\b(?!edək\b|gedək\b)\w*dək\b",  # "edək/gedək" feildir, "-dək" deyil  # "2027-dək", "ilədək", "... a dək"
}

# Əlavə edilməsi qadağan olan sözlər (prompt qaydası 3): orijinalda yoxdursa, çıxışda da olmamalıdır
NO_ADD_WORDS = {
    "yalnız": r"yalnız",
    "mütləq": r"mütləq",
    "heç vaxt": r"heç vaxt",
    "təxminən": r"təxminən",
}

# Rəqəmlər: 16,5 / 3,60 / 2026 / 5.1 kimi formatlar
NUMBER_RE = re.compile(r"\d+(?:[.,]\d+)*")

# Bəndin əvvəlindəki nömrə ("1. ", "5.1. ") — məzmun deyil, yoxlanmır
ENUM_PREFIX_RE = re.compile(r"^\s*\d+(?:\.\d+)*\.\s+")

# Orijinalda sitat/istinad ifadəsi
ATTR_SRC_RE = re.compile(r"bildirib|deyib|sözlərinə görə|qeyd edib")
# Çıxışda qəbul olunan istinad ifadələri (zaman/forma dəyişə bilər)
ATTR_OUT_RE = re.compile(
    r"bildir|dedi|deyib|deyir|söylə|sözlərinə görə|fikrincə|qeyd ed|qeyd et|əlavə ed|açıqla"
)

FORMAT_NOISE_RE = re.compile(r"\*\*|^\s*#|\[\d+\]", re.MULTILINE)


def az_lower(text):
    # Python-un lower() funksiyası "İ"-ni "i̇" edir və "I"-ni "ı" etmir
    return text.replace("İ", "i").replace("I", "ı").lower()


def extract_numbers(text):
    return NUMBER_RE.findall(text)


def split_sentences(text):
    parts = re.split(r"(?<=[.!?…])\s+|\n+", text)
    return [p.strip() for p in parts if p.strip()]


def count_words(text):
    return len(re.findall(r"[\w\d]+(?:[-'.,][\w\d]+)*", text))


def check_level(original, simple, level):
    orig_lower = az_lower(original)
    out_lower = az_lower(simple)

    # 1) Rəqəmlər
    orig_numbers = extract_numbers(ENUM_PREFIX_RE.sub("", original))
    out_numbers = set(extract_numbers(simple))
    missing_numbers = []
    for n in orig_numbers:
        if n not in out_numbers and n not in missing_numbers:
            missing_numbers.append(n)

    # 2) Qorunan sözlər
    missing_words = []
    for name, pattern in PROTECTED_WORDS.items():
        if re.search(pattern, orig_lower) and not re.search(pattern, out_lower):
            missing_words.append(name)

    # 2b) Əlavə edilmiş qadağan sözlər
    added_words = []
    for name, pattern in NO_ADD_WORDS.items():
        if re.search(pattern, out_lower) and not re.search(pattern, orig_lower):
            added_words.append(name)

    # 3) Uzun cümlələr
    limit = MAX_SENT_WORDS[level]
    long_sentences = 0
    for sent in split_sentences(simple):
        if count_words(sent) > limit:
            long_sentences += 1

    # 4) Markdown və [rəqəm] qalığı
    format_noise = bool(FORMAT_NOISE_RE.search(simple))

    # 5) Sitat/istinad ifadəsi
    attribution_ok = True
    if ATTR_SRC_RE.search(orig_lower):
        attribution_ok = bool(ATTR_OUT_RE.search(out_lower))

    return {
        "missing_numbers": missing_numbers,
        "missing_words": missing_words,
        "added_words": added_words,
        "long_sentences": long_sentences,
        "format_noise": format_noise,
        "attribution_ok": attribution_ok,
    }


def check_item(original, simple_dict):
    result = {}
    for level in LEVELS:
        result[level] = check_level(original, simple_dict.get(level, ""), level)
    return result


def level_problems(c):
    """Bir səviyyənin problemlərini qısa siyahı kimi qaytarır (boşdursa — OK)."""
    probs = []
    if c["missing_numbers"]:
        probs.append("rəqəm=" + ",".join(c["missing_numbers"]))
    if c["missing_words"]:
        probs.append("söz=" + ",".join(c["missing_words"]))
    if c.get("added_words"):
        probs.append("əlavə=" + ",".join(c["added_words"]))
    if c["long_sentences"]:
        probs.append("uzun=" + str(c["long_sentences"]))
    if c["format_noise"]:
        probs.append("format")
    if not c["attribution_ok"]:
        probs.append("istinad")
    return probs


def summarize(checks):
    """Bir bəndin checks nəticəsini bir sətirlik xülasəyə çevirir."""
    parts = []
    for level in LEVELS:
        probs = level_problems(checks[level])
        parts.append(level + ": " + (" ".join(probs) if probs else "OK"))
    return " | ".join(parts)


def summarize_file(path):
    items = []
    if not os.path.exists(path):
        print("Fayl tapılmadı:", path)
        return
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))

    print("Fayl:", path)
    print("Bənd sayı:", len(items))
    if not items:
        return

    totals = {}
    for level in LEVELS:
        totals[level] = {"missing_numbers": 0, "missing_words": 0, "long_sentences": 0,
                         "format_noise": 0, "attribution_fail": 0, "clean": 0}

    problem_lines = []
    for item in items:
        checks = check_item(item["text"], item["simple"])
        has_problem = False
        for level in LEVELS:
            c = checks[level]
            t = totals[level]
            if c["missing_numbers"]:
                t["missing_numbers"] += 1
            if c["missing_words"]:
                t["missing_words"] += 1
            t["long_sentences"] += c["long_sentences"]
            if c["format_noise"]:
                t["format_noise"] += 1
            if not c["attribution_ok"]:
                t["attribution_fail"] += 1
            if not level_problems(c):
                t["clean"] += 1
            else:
                has_problem = True
        if has_problem:
            problem_lines.append(item["id"] + "  " + summarize(checks))

    print()
    print("Səviyyə üzrə (bənd sayı; uzun cümlələr — cəmi cümlə sayı):")
    header = "{:<10} {:>8} {:>8} {:>8} {:>8} {:>8} {:>8}".format(
        "səviyyə", "rəqəm", "söz", "uzun", "format", "istinad", "təmiz")
    print(header)
    for level in LEVELS:
        t = totals[level]
        print("{:<10} {:>8} {:>8} {:>8} {:>8} {:>8} {:>8}".format(
            level, t["missing_numbers"], t["missing_words"], t["long_sentences"],
            t["format_noise"], t["attribution_fail"], str(t["clean"]) + "/" + str(len(items))))

    print()
    print("Problemli bəndlər:", len(problem_lines))
    for line in problem_lines:
        print("  " + line)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if len(sys.argv) < 2:
        print("İstifadə: python src/checks.py data/generated/parallel_v0.jsonl")
        sys.exit(1)
    summarize_file(sys.argv[1])
