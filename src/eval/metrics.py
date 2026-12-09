"""AzSimple — SARI və BERTScore qiymətləndirmə metrikləri.

SARI:
  - Əgər `easse` və ya Hugging Face `evaluate` quraşdırılıbsa, istəyə görə onları
    istifadə edə bilər; əks halda Xu et al. (2016) / EASSE alqoritminin dəqiq
    pure-Python tətbiqi (keep, add, delete + SARI 0-100) avtomatik işləyir.

BERTScore:
  - Çoxdilli model (`bert-base-multilingual-cased` və ya `xlm-roberta-base`)
    ilə `bert-score` kitabxanası üzərindən hesablanır.
"""

from collections import Counter
import re

from .readability import az_lower

TOKEN_SPLIT_RE = re.compile(r"\w+|[^\w\s]", re.UNICODE)


def _tokenize_sari(text: str) -> list[str]:
    """SARI üçün sadə, dilə-uyğun tokenləşdirmə (Azərbaycanca kiçik hərf ilə)."""
    return TOKEN_SPLIT_RE.findall(az_lower(text))


def _ngrams(tokens: list[str], n: int) -> Counter:
    if len(tokens) < n:
        return Counter()
    return Counter(tuple(tokens[i : i + n]) for i in range(len(tokens) - n + 1))


def _sari_sentence_components(
    source: str,
    prediction: str,
    references: list[str],
    max_n: int = 4,
) -> tuple[float, float, float, float]:
    """Xu et al. (2016) / EASSE formulu ilə bir cümlənin (sari, keep, add, del) balları (0-100)."""
    src_toks = _tokenize_sari(source)
    pred_toks = _tokenize_sari(prediction)
    ref_toks_list = [_tokenize_sari(r) for r in references]
    n_refs = len(ref_toks_list)

    keep_scores = []
    add_scores = []
    del_scores = []

    for n in range(1, max_n + 1):
        src_ng = _ngrams(src_toks, n)
        pred_ng = _ngrams(pred_toks, n)

        # İstinadlar üzrə n-qram tezlikləri (EASSE: hər istinadda binary presence, sonra cəm)
        ref_ng_presence = Counter()
        for r_toks in ref_toks_list:
            for gram in _ngrams(r_toks, n):
                ref_ng_presence[gram] += 1

        # --- KEEP ---
        # Orijinalda və proqnozda olan n-qramlar (binary set, EASSE qaydası)
        src_set = set(src_ng.keys())
        pred_set = set(pred_ng.keys())
        keep_pred = src_set & pred_set

        keep_match = sum(ref_ng_presence[g] / n_refs for g in keep_pred)
        keep_prec = keep_match / len(keep_pred) if keep_pred else 1.0

        keep_ref_total = sum(ref_ng_presence[g] / n_refs for g in src_set)
        keep_rec = keep_match / keep_ref_total if keep_ref_total > 0 else 1.0

        if keep_prec + keep_rec > 0:
            keep_f1 = 2 * keep_prec * keep_rec / (keep_prec + keep_rec)
        else:
            keep_f1 = 0.0
        keep_scores.append(keep_f1)

        # --- ADD ---
        # Proqnozda olub, orijinalda olmayan n-qramlar
        add_pred = pred_set - src_set
        ref_any = set(ref_ng_presence.keys())
        add_ref = ref_any - src_set

        add_match = len(add_pred & add_ref)
        add_prec = add_match / len(add_pred) if add_pred else 1.0
        add_rec = add_match / len(add_ref) if add_ref else 1.0

        if add_prec + add_rec > 0:
            add_f1 = 2 * add_prec * add_rec / (add_prec + add_rec)
        else:
            add_f1 = 0.0
        add_scores.append(add_f1)

        # --- DELETE ---
        # Orijinalda olub, proqnozda olmayan n-qramlar (yalnız precision, Xu et al. 2016)
        del_pred = src_set - pred_set
        del_match = sum((n_refs - ref_ng_presence[g]) / n_refs for g in del_pred)
        del_prec = del_match / len(del_pred) if del_pred else 1.0
        del_scores.append(del_prec)

    keep_avg = 100.0 * sum(keep_scores) / max_n
    add_avg = 100.0 * sum(add_scores) / max_n
    del_avg = 100.0 * sum(del_scores) / max_n
    sari = (keep_avg + add_avg + del_avg) / 3.0
    return sari, keep_avg, add_avg, del_avg


def compute_sari(
    sources: list[str],
    predictions: list[str],
    references: list[list[str]],
    backend: str = "auto",
) -> dict:
    """Korpus üzrə SARI (0-100) hesablayır.

    Args:
        sources: Orijinal (mürəkkəb) mətnlər siyahısı.
        predictions: Modelin sadələşdirdiyi mətnlər siyahısı.
        references: Hər mətn üçün istinad (gold) sadə mətnlər siyahısı (list of list[str]).
        backend: "auto" | "easse" | "evaluate" | "builtin".

    Returns:
        {"sari": float, "keep": float|None, "add": float|None, "delete": float|None, "backend": str}
    """
    if not (len(sources) == len(predictions) == len(references)):
        raise ValueError(
            f"Uzunluqlar uyğun gəlmir: sources={len(sources)}, "
            f"predictions={len(predictions)}, references={len(references)}"
        )
    if not sources:
        return {"sari": 0.0, "keep": None, "add": None, "delete": None, "backend": backend}

    # İstinadları list[list[str]] formasına normallaşdır
    norm_refs = [[r] if isinstance(r, str) else list(r) for r in references]

    if backend in ("auto", "easse"):
        try:
            from easse.sari import get_corpus_sari_operation_scores

            # EASSE formatı: refs_sents = [[ref1_sent1, ref1_sent2, ...], ...]
            max_refs = max(len(r) for r in norm_refs)
            refs_transposed = [
                [r[i] if i < len(r) else r[-1] for r in norm_refs]
                for i in range(max_refs)
            ]
            add_s, keep_s, del_s = get_corpus_sari_operation_scores(
                sources, predictions, refs_transposed
            )
            sari = (add_s + keep_s + del_s) / 3.0
            return {
                "sari": round(float(sari), 2),
                "keep": round(float(keep_s), 2),
                "add": round(float(add_s), 2),
                "delete": round(float(del_s), 2),
                "backend": "easse",
            }
        except ImportError:
            if backend == "easse":
                raise

    if backend in ("auto", "evaluate"):
        try:
            import evaluate

            sari_metric = evaluate.load("sari")
            res = sari_metric.compute(
                sources=sources, predictions=predictions, references=norm_refs
            )
            return {
                "sari": round(float(res["sari"]), 2),
                "keep": None,
                "add": None,
                "delete": None,
                "backend": "hf_evaluate",
            }
        except ImportError:
            if backend == "evaluate":
                raise

    # Pure-Python fallback (Xu et al. 2016)
    saris, keeps, adds, dels = [], [], [], []
    for src, pred, refs in zip(sources, predictions, norm_refs):
        s, k, a, d = _sari_sentence_components(src, pred, refs)
        saris.append(s)
        keeps.append(k)
        adds.append(a)
        dels.append(d)

    n = len(saris)
    return {
        "sari": round(sum(saris) / n, 2),
        "keep": round(sum(keeps) / n, 2),
        "add": round(sum(adds) / n, 2),
        "delete": round(sum(dels) / n, 2),
        "backend": "builtin",
    }


_BERTSCORER_CACHE: dict[tuple[str, str | None], object] = {}


def _get_bertscorer(model_type: str, device: str | None = None):
    """BERTScorer modelini yalnız bir dəfə yaddaşa yükləyib keşləyir."""
    key = (model_type, device)
    if key in _BERTSCORER_CACHE:
        return _BERTSCORER_CACHE[key]

    try:
        from bert_score import BERTScorer
    except ImportError as exc:
        raise ImportError(
            "BERTScore üçün `bert-score` paketi lazımdır. Quraşdırmaq üçün:\n"
            "    pip install bert-score"
        ) from exc

    # Harmless lm_head UNEXPECTED xəbərdarlığını gizlət
    try:
        from transformers import logging as hf_logging

        prev_verbosity = hf_logging.get_verbosity()
        hf_logging.set_verbosity_error()
    except Exception:
        hf_logging = None
        prev_verbosity = None

    try:
        scorer = BERTScorer(model_type=model_type, device=device, rescale_with_baseline=False)
    finally:
        if hf_logging is not None and prev_verbosity is not None:
            hf_logging.set_verbosity(prev_verbosity)

    _BERTSCORER_CACHE[key] = scorer
    return scorer


def compute_bertscore_per_item(
    predictions: list[str],
    references: list[str],
    model_type: str = "xlm-roberta-base",
    batch_size: int = 16,
    device: str | None = None,
) -> list[dict]:
    """Hər bir nümunə üçün BERTScore (precision, recall, f1 — 0-100) qaytarır."""
    if len(predictions) != len(references):
        raise ValueError(
            f"Uzunluqlar uyğun gəlmir: predictions={len(predictions)}, references={len(references)}"
        )
    if not predictions:
        return []

    scorer = _get_bertscorer(model_type=model_type, device=device)
    p, r, f1 = scorer.score(predictions, references, batch_size=batch_size, verbose=False)
    return [
        {
            "precision": float(pi) * 100.0,
            "recall": float(ri) * 100.0,
            "f1": float(fi) * 100.0,
        }
        for pi, ri, fi in zip(p.tolist(), r.tolist(), f1.tolist())
    ]


def compute_bertscore(
    predictions: list[str],
    references: list[str],
    model_type: str = "xlm-roberta-base",
    batch_size: int = 16,
    device: str | None = None,
) -> dict:
    """Çoxdilli BERTScore (Precision, Recall, F1 — 0-100 miqyasında) hesablayır.

    Args:
        predictions: Model çıxışları.
        references: İstinad (və ya semantik qorunma üçün orijinal) mətnlər.
        model_type: Çoxdilli transformer modeli (standart: "xlm-roberta-base",
            alternativ: "bert-base-multilingual-cased").
        batch_size: Batch ölçüsü.
        device: "cuda", "cpu" və ya None (avtomatik).
    """
    if not predictions:
        return {"precision": 0.0, "recall": 0.0, "f1": 0.0, "model_type": model_type}

    items = compute_bertscore_per_item(
        predictions, references, model_type=model_type, batch_size=batch_size, device=device
    )
    n = len(items)
    return {
        "precision": round(sum(x["precision"] for x in items) / n, 2),
        "recall": round(sum(x["recall"] for x in items) / n, 2),
        "f1": round(sum(x["f1"] for x in items) / n, 2),
        "model_type": model_type,
    }
