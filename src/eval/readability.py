"""AzSimple — Azərbaycan dili üçün oxunaqlılıq göstəriciləri.

Hesablanan göstəricilər:
  - avg_sentence_len: orta cümlə uzunluğu (söz / cümlə)
  - avg_syllables_per_word: sözdə orta heca sayı (AZ dilində heca sayı = sait sayı)
  - long_word_ratio: uzun söz faizi (>= 4 hecalı sözlərin faizi)
  - avg_word_len: orta söz uzunluğu (hərf sayı)
  - sentence_count, word_count: cümlə və söz sayı
  - compression_ratio: orijinal mətn verilərsə, sadə / orijinal söz nisbəti

İstifadə:
    python src/eval/readability.py data/generated/parallel_v1.jsonl
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict

# Azərbaycan əlifbasının 9 saiti (kiçik)
AZ_VOWELS = set("aıoueəiöü")

# Bəndin əvvəlindəki nömrə ("1. ", "5.1. ") — məzmun deyil
ENUM_PREFIX_RE = re.compile(r"^\s*\d+(?:\.\d+)*\.\s+")

# Söz tokenləri: hərflər (o cümlədən Azərbaycan hərfləri) və tireli sözlər
WORD_RE = re.compile(r"[A-Za-zƏəÖöÜüĞğŞşÇçİı]+(?:-[A-Za-zƏəÖöÜüĞğŞşÇçİı]+)*")
TOKEN_RE = re.compile(r"[\w\d]+(?:[-'.,][\w\d]+)*", re.UNICODE)

LEVEL_MAP = {
    "usaq": "usaq",
    "uşaq": "usaq",
    "yeniyetme": "yeniyetme",
    "yeniyetmə": "yeniyetme",
    "umumi": "umumi",
    "ümumi": "umumi",
}
LEVELS = ["usaq", "yeniyetme", "umumi"]


def az_lower(text: str) -> str:
    """Azərbaycan dili üçün düzgün kiçik hərfə çevirmə (İ->i, I->ı)."""
    return text.replace("İ", "i").replace("I", "ı").lower()


def strip_enum_prefix(text: str) -> str:
    return ENUM_PREFIX_RE.sub("", text).strip()


def split_sentences(text: str) -> list[str]:
    cleaned = strip_enum_prefix(text)
    if not cleaned:
        return []
    parts = re.split(r"(?<=[.!?…])\s+|\n+", cleaned)
    return [p.strip() for p in parts if p.strip()]


def extract_words(text: str) -> list[str]:
    """Yalnız hərflərdən ibarət sözləri çıxarır (heca hesabı üçün)."""
    return WORD_RE.findall(strip_enum_prefix(text))


def count_syllables_az(word: str) -> int:
    """Azərbaycan dilində heca sayı = saitlərin sayı."""
    return sum(1 for ch in az_lower(word) if ch in AZ_VOWELS)


def readability_metrics(
    text: str,
    source_text: str | None = None,
    long_word_min_syllables: int = 4,
) -> dict:
    """Bir mətn üçün Azərbaycanca oxunaqlılıq göstəricilərini hesablayır."""
    cleaned = strip_enum_prefix(text)
    sentences = split_sentences(cleaned)
    tokens = TOKEN_RE.findall(cleaned)
    words = extract_words(cleaned)

    n_sent = len(sentences)
    n_tokens = len(tokens)
    n_words = len(words)

    syllables = [count_syllables_az(w) for w in words]
    long_words = sum(1 for s in syllables if s >= long_word_min_syllables)

    result = {
        "sentence_count": n_sent,
        "word_count": n_tokens,
        "avg_sentence_len": round(n_tokens / max(n_sent, 1), 2),
        "avg_syllables_per_word": round(sum(syllables) / max(n_words, 1), 3),
        "long_word_ratio": round(100.0 * long_words / max(n_words, 1), 2),
        "avg_word_len": round(
            sum(len(w.replace("-", "")) for w in words) / max(n_words, 1), 2
        ),
    }

    if source_text is not None:
        src_tokens = TOKEN_RE.findall(strip_enum_prefix(source_text))
        result["compression_ratio"] = round(n_tokens / max(len(src_tokens), 1), 3)

    return result


def readability_summary(
    texts: list[str],
    sources: list[str] | None = None,
    long_word_min_syllables: int = 4,
) -> dict:
    """Mətnlər siyahısı üzrə orta oxunaqlılıq göstəricilərini hesablayır."""
    if not texts:
        return {}
    rows = [
        readability_metrics(
            t,
            source_text=sources[i] if sources is not None else None,
            long_word_min_syllables=long_word_min_syllables,
        )
        for i, t in enumerate(texts)
    ]
    keys = [
        "avg_sentence_len",
        "avg_syllables_per_word",
        "long_word_ratio",
        "avg_word_len",
    ]
    if sources is not None:
        keys.append("compression_ratio")

    summary = {"count": len(rows)}
    for k in keys:
        summary[k] = round(sum(r[k] for r in rows) / len(rows), 3)
    return summary


def _load_jsonl(path: str) -> list[dict]:
    items = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if line.strip():
                items.append(json.loads(line))
    return items


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="JSONL faylı üzrə Azərbaycanca oxunaqlılıq statistikasını hesablayır."
    )
    parser.add_argument("input", help="JSONL faylının yolu")
    parser.add_argument(
        "--long-syllables",
        type=int,
        default=4,
        help="Uzun söz üçün minimum heca sayı (standart: 4)",
    )
    parser.add_argument("--out", default=None, help="Nəticəni JSON kimi saxlamaq üçün yol")
    args = parser.parse_args()

    if not os.path.exists(args.input):
        print(f"Fayl tapılmadı: {args.input}", file=sys.stderr)
        sys.exit(1)

    items = _load_jsonl(args.input)
    by_level_texts: dict[str, list[str]] = defaultdict(list)
    by_level_sources: dict[str, list[str]] = defaultdict(list)
    source_texts: list[str] = []

    for item in items:
        src = item.get("text", "")
        if src:
            source_texts.append(src)
        simple = item.get("simple")
        if isinstance(simple, dict):
            for lvl, txt in simple.items():
                norm_lvl = LEVEL_MAP.get(lvl, lvl)
                if txt:
                    by_level_texts[norm_lvl].append(txt)
                    by_level_sources[norm_lvl].append(src)
        elif isinstance(simple, str) and simple:
            lvl = LEVEL_MAP.get(item.get("level", "umumi"), item.get("level", "umumi"))
            by_level_texts[lvl].append(simple)
            by_level_sources[lvl].append(src)

    report = {
        "file": args.input,
        "items": len(items),
        "long_word_min_syllables": args.long_syllables,
        "source": readability_summary(
            source_texts, long_word_min_syllables=args.long_syllables
        ),
        "levels": {},
    }

    print(f"Fayl: {args.input} ({len(items)} qeyd)")
    print()
    header = (
        f"{'Səviyyə':<12} {'Say':>5} {'Cümlə uz.':>10} {'Heca/söz':>10} "
        f"{'Uzun söz%':>10} {'Söz uz.':>8} {'Sıxılma':>8}"
    )
    print(header)
    print("-" * len(header))

    s = report["source"]
    if s:
        print(
            f"{'orijinal':<12} {s['count']:>5} {s['avg_sentence_len']:>10.2f} "
            f"{s['avg_syllables_per_word']:>10.3f} {s['long_word_ratio']:>9.2f}% "
            f"{s['avg_word_len']:>8.2f} {'1.000':>8}"
        )

    ordered_levels = [l for l in LEVELS if l in by_level_texts] + [
        l for l in by_level_texts if l not in LEVELS
    ]
    for lvl in ordered_levels:
        stat = readability_summary(
            by_level_texts[lvl],
            sources=by_level_sources[lvl],
            long_word_min_syllables=args.long_syllables,
        )
        report["levels"][lvl] = stat
        print(
            f"{lvl:<12} {stat['count']:>5} {stat['avg_sentence_len']:>10.2f} "
            f"{stat['avg_syllables_per_word']:>10.3f} {stat['long_word_ratio']:>9.2f}% "
            f"{stat['avg_word_len']:>8.2f} {stat['compression_ratio']:>8.3f}"
        )

    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(report, f, ensure_ascii=False, indent=2)
        print(f"\nNəticə saxlanıldı: {args.out}")


if __name__ == "__main__":
    main()
