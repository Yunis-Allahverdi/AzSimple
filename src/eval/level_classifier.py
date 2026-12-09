"""AzSimple — Azərbaycanca səviyyə klassifikatoru (Hissə 4, Həftə 2).

Mətni üç oxunaqlılıq səviyyəsinə təsnif edir: `usaq`, `yeniyetme`, `umumi`.
Həm Leylanın korpusu (`corpus_v1.jsonl` — `text` + `level`/`src_level`),
həm də Hissə 2-nin `data/train/{train,val,test}.jsonl` və `parallel_*.jsonl`
formatlarını birbaşa dəstəkləyir.

İstifadə nümunələri:
  1) Öyrətmə (ayrı train/val/test faylları ilə):
     python3 -m src.eval.level_classifier train \
       --train data/train/train.jsonl \
       --val data/train/val.jsonl \
       --test data/train/test.jsonl \
       --out-model runs/level_classifier.joblib \
       --out-metrics runs/level_classifier_metrics.json

  2) Öyrətmə (tək korpus faylı ilə — avtomatik stratified split + 5-fold CV):
     python3 -m src.eval.level_classifier train \
       --corpus data/corpus_v1.jsonl \
       --out-model runs/level_classifier.joblib

  3) Model çıxışlarını yoxlama ("istənilən səviyyəyə düşdümü?" faizi):
     python3 -m src.eval.level_classifier evaluate \
       --model runs/level_classifier.joblib \
       --pred data/generated/parallel_v1.jsonl

  4) Tək mətn üzərində proqnoz:
     python3 -m src.eval.level_classifier predict \
       --model runs/level_classifier.joblib \
       --text "Dövlət orqanı iş qaydalarına nəzarət edir."
"""

import argparse
from collections import Counter, defaultdict
from datetime import datetime
import json
import math
import os
import re
import sys

import joblib
import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import FeatureUnion, Pipeline
from sklearn.preprocessing import StandardScaler

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from src.eval.readability import (
    LEVELS,
    az_lower,
    count_syllables_az,
    extract_words,
    readability_metrics,
    strip_enum_prefix,
)

# Korpus və datasetlərdəki müxtəlif səviyyə adlarını 3 standart sinfə çevirir
EXTENDED_LEVEL_MAP = {
    "usaq": "usaq",
    "uşaq": "usaq",
    "child": "usaq",
    "1-4": "usaq",
    "yeniyetme": "yeniyetme",
    "yeniyetmə": "yeniyetme",
    "teen": "yeniyetme",
    "5-9": "yeniyetme",
    "umumi": "umumi",
    "ümumi": "umumi",
    "boyuk": "umumi",
    "böyük": "umumi",
    "adult": "umumi",
    "general": "umumi",
    "10-11": "umumi",
}

PUNCT_RE = re.compile(r"[,;:()\"'—–-]")


def normalize_level(raw: str | None) -> str | None:
    if not raw:
        return None
    return EXTENDED_LEVEL_MAP.get(az_lower(str(raw).strip()))


def extract_feature_vector(text: str) -> list[float]:
    """Bir mətn üçün oxunaqlılıq və sadə linqvistik xüsusiyyət vektoru."""
    m = readability_metrics(text)
    cleaned = strip_enum_prefix(text)
    words = extract_words(cleaned)
    n_words = max(len(words), 1)

    syllables = [count_syllables_az(w) for w in words]
    syl3_ratio = 100.0 * sum(1 for s in syllables if s >= 3) / n_words
    syl5_ratio = 100.0 * sum(1 for s in syllables if s >= 5) / n_words
    unique_ratio = len({az_lower(w) for w in words}) / n_words
    punct_per_word = len(PUNCT_RE.findall(cleaned)) / n_words
    log_words = math.log1p(m["word_count"])

    return [
        m["avg_sentence_len"],
        m["avg_syllables_per_word"],
        m["long_word_ratio"],
        m["avg_word_len"],
        syl3_ratio,
        syl5_ratio,
        unique_ratio,
        punct_per_word,
        log_words,
    ]


FEATURE_NAMES = [
    "avg_sentence_len",
    "avg_syllables_per_word",
    "long_word_ratio",
    "avg_word_len",
    "syllable_3plus_ratio",
    "syllable_5plus_ratio",
    "type_token_ratio",
    "punct_per_word",
    "log_word_count",
]


class ReadabilityFeatureExtractor(BaseEstimator, TransformerMixin):
    """scikit-learn Pipeline üçün Azərbaycanca oxunaqlılıq transformatoru."""

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        return np.array([extract_feature_vector(t) for t in X], dtype=np.float64)


def build_pipeline(feature_mode: str = "combined", c_value: float = 1.0) -> Pipeline:
    """Baseline səviyyə klassifikatoru pipeline-ı qurur.

    feature_mode:
      - "readability": yalnız Azərbaycanca oxunaqlılıq xüsusiyyətləri + LogisticRegression
      - "combined": oxunaqlılıq + simvol n-qram TF-IDF (3-5) + LogisticRegression
    """
    readability_branch = Pipeline(
        [
            ("extract", ReadabilityFeatureExtractor()),
            ("scale", StandardScaler()),
        ]
    )

    if feature_mode == "readability":
        features = readability_branch
    elif feature_mode == "combined":
        char_tfidf = TfidfVectorizer(
            preprocessor=az_lower,
            analyzer="char_wb",
            ngram_range=(3, 5),
            min_df=2,
            max_features=8000,
            sublinear_tf=True,
        )
        features = FeatureUnion(
            [
                ("readability", readability_branch),
                ("char_tfidf", char_tfidf),
            ],
            transformer_weights={"readability": 1.0, "char_tfidf": 1.0},
        )
    else:
        raise ValueError(f"Naməlum feature_mode: {feature_mode}")

    clf = LogisticRegression(
        C=c_value,
        max_iter=1000,
        class_weight="balanced",
        random_state=42,
    )
    return Pipeline([("features", features), ("clf", clf)])


def load_labeled_texts(path: str, text_field: str = "auto") -> list[dict]:
    """JSONL faylından (text, level, id, domain) qeydlərini oxuyur.

    Dəstəklənən formatlar:
      1) Səviyyə korpusu (Hissə 1): {"text": "...", "level": "usaq"} və ya "src_level"
      2) Təksəviyyəli paralel (Hissə 2 train): {"text": "...", "level": "uşaq", "simple": "..."}
      3) Çoxsəviyyəli paralel: {"text": "...", "simple": {"usaq": "...", "yeniyetme": "...", "umumi": "..."}}
    """
    rows = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            item = json.loads(line)
            item_id = str(item.get("id", len(rows)))
            domain = item.get("domain", "unknown")
            simple = item.get("simple")

            # Format 3: çoxsəviyyəli {"simple": {"usaq": ..., ...}}
            if isinstance(simple, dict):
                for raw_lvl, txt in simple.items():
                    lvl = normalize_level(raw_lvl)
                    if lvl and txt:
                        rows.append(
                            {
                                "id": item_id,
                                "domain": domain,
                                "text": str(txt),
                                "level": lvl,
                            }
                        )
                continue

            # Format 2: təksəviyyəli paralel {"level": ..., "simple": "..."}
            if isinstance(simple, str) and simple and text_field in ("auto", "simple"):
                lvl = normalize_level(item.get("level"))
                if lvl:
                    rows.append(
                        {
                            "id": item_id,
                            "domain": domain,
                            "text": simple,
                            "level": lvl,
                        }
                    )
                    continue

            # Format 1: korpus {"text": "...", "level": ... / "src_level": ...}
            lvl = normalize_level(item.get("level") or item.get("src_level"))
            txt = item.get("text", "")
            if lvl and txt:
                rows.append(
                    {
                        "id": item_id,
                        "domain": domain,
                        "text": str(txt),
                        "level": lvl,
                    }
                )
    return rows


def _eval_split(pipe: Pipeline, rows: list[dict], split_name: str) -> dict:
    texts = [r["text"] for r in rows]
    y_true = [r["level"] for r in rows]
    y_pred = list(pipe.predict(texts))

    acc = float(accuracy_score(y_true, y_pred))
    macro_f1 = float(f1_score(y_true, y_pred, labels=LEVELS, average="macro", zero_division=0))
    cm = confusion_matrix(y_true, y_pred, labels=LEVELS).tolist()
    report_dict = classification_report(
        y_true, y_pred, labels=LEVELS, output_dict=True, zero_division=0
    )

    print(f"\n=== {split_name} ({len(rows)} nümunə) ===")
    print(f"Accuracy : {acc * 100:.2f}%")
    print(f"Macro-F1 : {macro_f1 * 100:.2f}%")
    print(classification_report(y_true, y_pred, labels=LEVELS, digits=3, zero_division=0))
    print("Confusion Matrix (sətir = həqiqi, sütun = proqnoz):")
    print(f"{'':<12}" + "".join(f"{l:>11}" for l in LEVELS))
    for lvl, row_vals in zip(LEVELS, cm):
        print(f"{lvl:<12}" + "".join(f"{v:>11}" for v in row_vals))

    return {
        "count": len(rows),
        "accuracy": round(acc * 100.0, 2),
        "macro_f1": round(macro_f1 * 100.0, 2),
        "confusion_matrix": {"labels": LEVELS, "matrix": cm},
        "per_class": {
            lvl: {
                "precision": round(report_dict[lvl]["precision"] * 100.0, 2),
                "recall": round(report_dict[lvl]["recall"] * 100.0, 2),
                "f1": round(report_dict[lvl]["f1-score"] * 100.0, 2),
                "support": int(report_dict[lvl]["support"]),
            }
            for lvl in LEVELS
        },
    }


def cmd_train(args):
    if args.corpus:
        all_rows = load_labeled_texts(args.corpus)
        if len(all_rows) < 15:
            print(f"Xəta: korpusda kifayət qədər nümunə yoxdur ({len(all_rows)}).", file=sys.stderr)
            sys.exit(1)
        labels = [r["level"] for r in all_rows]
        train_rows, test_rows = train_test_split(
            all_rows, test_size=args.test_size, stratify=labels, random_state=42
        )
        val_rows = []
        source_desc = args.corpus
    else:
        if not args.train:
            print("Xəta: --corpus və ya --train verilməlidir.", file=sys.stderr)
            sys.exit(1)
        train_rows = load_labeled_texts(args.train)
        val_rows = load_labeled_texts(args.val) if args.val else []
        test_rows = load_labeled_texts(args.test) if args.test else []
        source_desc = args.train

    print(f"Öyrətmə mənbəyi : {source_desc}")
    print(f"Xüsusiyyətlər   : {args.features} (C={args.C})")
    print(f"Train bölgüsü   : {dict(Counter(r['level'] for r in train_rows))}")

    pipe = build_pipeline(feature_mode=args.features, c_value=args.C)

    # 5-fold cross-validation train üzərində
    X_train = [r["text"] for r in train_rows]
    y_train = [r["level"] for r in train_rows]
    min_class = min(Counter(y_train).values())
    n_splits = min(5, min_class)
    cv_summary = None
    if n_splits >= 2:
        cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=42)
        cv_scores = cross_val_score(pipe, X_train, y_train, cv=cv, scoring="f1_macro")
        cv_summary = {
            "folds": n_splits,
            "macro_f1_mean": round(float(cv_scores.mean()) * 100.0, 2),
            "macro_f1_std": round(float(cv_scores.std()) * 100.0, 2),
        }
        print(
            f"{n_splits}-fold CV Macro-F1: "
            f"{cv_summary['macro_f1_mean']:.2f}% ± {cv_summary['macro_f1_std']:.2f}%"
        )

    pipe.fit(X_train, y_train)

    metrics = {
        "meta": {
            "date": datetime.now().isoformat(timespec="seconds"),
            "source": source_desc,
            "features": args.features,
            "C": args.C,
            "train_count": len(train_rows),
            "train_distribution": dict(Counter(y_train)),
        },
        "cv": cv_summary,
        "splits": {},
    }

    if val_rows:
        metrics["splits"]["val"] = _eval_split(pipe, val_rows, "VALIDATION")
    if test_rows:
        metrics["splits"]["test"] = _eval_split(pipe, test_rows, "TEST")

    if args.out_model:
        os.makedirs(os.path.dirname(args.out_model) or ".", exist_ok=True)
        joblib.dump(
            {
                "pipeline": pipe,
                "meta": metrics["meta"],
                "levels": LEVELS,
            },
            args.out_model,
        )
        print(f"\nModel saxlanıldı: {args.out_model}")

    if args.out_metrics:
        os.makedirs(os.path.dirname(args.out_metrics) or ".", exist_ok=True)
        with open(args.out_metrics, "w", encoding="utf-8") as f:
            json.dump(metrics, f, ensure_ascii=False, indent=2)
        print(f"Metriklər saxlanıldı: {args.out_metrics}")


def cmd_evaluate(args):
    bundle = joblib.load(args.model)
    pipe: Pipeline = bundle["pipeline"]

    rows = load_labeled_texts(args.pred, text_field="simple")
    if not rows:
        print(f"Xəta: {args.pred} faylında qiymətləndiriləcək nümunə tapılmadı.", file=sys.stderr)
        sys.exit(1)

    texts = [r["text"] for r in rows]
    targets = [r["level"] for r in rows]
    preds = list(pipe.predict(texts))

    overall_hit = 100.0 * sum(t == p for t, p in zip(targets, preds)) / len(rows)

    by_target = defaultdict(lambda: {"total": 0, "hit": 0, "dist": Counter()})
    for t, p in zip(targets, preds):
        by_target[t]["total"] += 1
        if t == p:
            by_target[t]["hit"] += 1
        by_target[t]["dist"][p] += 1

    print(f"Klassifikator : {args.model}")
    print(f"Yoxlanan fayl : {args.pred} ({len(rows)} nümunə)")
    print(f"\nİstənilən səviyyəyə düşmə faizi (ÜMUMİ): {overall_hit:.2f}%\n")

    header = f"{'Hədəf səviyyə':<14} {'Say':>5} {'Düşdü%':>8} | {'→usaq':>7} {'→yeniy.':>8} {'→umumi':>7}"
    print(header)
    print("-" * len(header))
    per_level_report = {}
    for lvl in LEVELS:
        if lvl not in by_target:
            continue
        info = by_target[lvl]
        hit_pct = 100.0 * info["hit"] / info["total"]
        dist = info["dist"]
        print(
            f"{lvl:<14} {info['total']:>5} {hit_pct:>7.1f}% | "
            f"{dist['usaq']:>7} {dist['yeniyetme']:>8} {dist['umumi']:>7}"
        )
        per_level_report[lvl] = {
            "count": info["total"],
            "hit_rate": round(hit_pct, 2),
            "predicted_distribution": {k: int(dist[k]) for k in LEVELS},
        }

    result = {
        "meta": {
            "date": datetime.now().isoformat(timespec="seconds"),
            "classifier_model": args.model,
            "pred_file": args.pred,
            "count": len(rows),
        },
        "overall_target_hit_rate": round(overall_hit, 2),
        "by_target_level": per_level_report,
    }

    if args.out:
        os.makedirs(os.path.dirname(args.out) or ".", exist_ok=True)
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(result, f, ensure_ascii=False, indent=2)
        print(f"\nNəticə saxlanıldı: {args.out}")


def cmd_predict(args):
    bundle = joblib.load(args.model)
    pipe: Pipeline = bundle["pipeline"]
    pred = pipe.predict([args.text])[0]
    probs = pipe.predict_proba([args.text])[0]
    classes = list(pipe.classes_)

    print(f"Proqnoz səviyyə: {pred}")
    print("Ehtimallar:")
    for cls in LEVELS:
        if cls in classes:
            idx = classes.index(cls)
            print(f"  {cls:<10}: {probs[idx] * 100:.1f}%")


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="AzSimple — Azərbaycanca səviyyə klassifikatoru (usaq / yeniyetme / umumi)."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_train = sub.add_parser("train", help="Klassifikatoru öyrət və qiymətləndir")
    p_train.add_argument("--corpus", default=None, help="Tək korpus JSONL faylı (məs. corpus_v1.jsonl)")
    p_train.add_argument("--train", default=None, help="Train JSONL faylı")
    p_train.add_argument("--val", default=None, help="Validation JSONL faylı")
    p_train.add_argument("--test", default=None, help="Test JSONL faylı")
    p_train.add_argument(
        "--features",
        choices=["readability", "combined"],
        default="combined",
        help="Xüsusiyyət dəsti: readability (yalnız oxunaqlılıq) və ya combined (+char TF-IDF)",
    )
    p_train.add_argument("--C", type=float, default=1.0, help="LogisticRegression C parametri")
    p_train.add_argument("--test-size", type=float, default=0.2, help="--corpus üçün test payı")
    p_train.add_argument("--out-model", default=None, help="Modeli saxlamaq üçün .joblib yolu")
    p_train.add_argument("--out-metrics", default=None, help="Metrikləri saxlamaq üçün .json yolu")
    p_train.set_defaults(func=cmd_train)

    p_eval = sub.add_parser("evaluate", help="Model çıxışlarının hədəf səviyyəyə uyğunluğunu ölç")
    p_eval.add_argument("--model", required=True, help="Öyrədilmiş .joblib model faylı")
    p_eval.add_argument("--pred", required=True, help="Model çıxışları JSONL faylı")
    p_eval.add_argument("--out", default=None, help="Nəticəni JSON kimi saxlamaq üçün yol")
    p_eval.set_defaults(func=cmd_evaluate)

    p_pred = sub.add_parser("predict", help="Tək mətnin səviyyəsini proqnozlaşdır")
    p_pred.add_argument("--model", required=True, help="Öyrədilmiş .joblib model faylı")
    p_pred.add_argument("--text", required=True, help="Yoxlanılacaq mətn")
    p_pred.set_defaults(func=cmd_predict)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
