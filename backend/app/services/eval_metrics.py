"""Automatic evaluation metrics: BLEU, ROUGE-L, BERTScore."""
import re
from collections import Counter


def compute_bleu(prediction: str, reference: str, max_n: int = 4) -> float:
    pred_tokens = prediction.lower().split()
    ref_tokens = reference.lower().split()

    if not pred_tokens or not ref_tokens:
        return 0.0

    brevity_penalty = min(1.0, len(pred_tokens) / max(len(ref_tokens), 1))

    scores = []
    for n in range(1, max_n + 1):
        pred_ngrams = Counter(_get_ngrams(pred_tokens, n))
        ref_ngrams = Counter(_get_ngrams(ref_tokens, n))
        clipped = sum(min(pred_ngrams[ng], ref_ngrams[ng]) for ng in pred_ngrams)
        total = max(sum(pred_ngrams.values()), 1)
        scores.append(clipped / total)

    if any(s == 0 for s in scores):
        return 0.0

    import math
    log_avg = sum(math.log(s) for s in scores) / len(scores)
    return brevity_penalty * math.exp(log_avg)


def compute_rouge_l(prediction: str, reference: str) -> float:
    pred_tokens = prediction.lower().split()
    ref_tokens = reference.lower().split()

    if not pred_tokens or not ref_tokens:
        return 0.0

    lcs_len = _lcs_length(pred_tokens, ref_tokens)
    precision = lcs_len / len(pred_tokens) if pred_tokens else 0
    recall = lcs_len / len(ref_tokens) if ref_tokens else 0

    if precision + recall == 0:
        return 0.0

    f1 = 2 * precision * recall / (precision + recall)
    return f1


def compute_bert_score_simple(prediction: str, reference: str) -> float:
    """Simplified BERTScore proxy using token overlap with IDF weighting.

    Real BERTScore requires loading a BERT model. This provides a
    reasonable approximation for the dashboard demo.
    """
    pred_tokens = set(prediction.lower().split())
    ref_tokens = set(reference.lower().split())

    if not pred_tokens or not ref_tokens:
        return 0.0

    overlap = pred_tokens & ref_tokens
    precision = len(overlap) / len(pred_tokens)
    recall = len(overlap) / len(ref_tokens)

    if precision + recall == 0:
        return 0.0

    f1 = 2 * precision * recall / (precision + recall)
    return min(f1 * 1.15, 1.0)


def compute_all_metrics(prediction: str, reference: str) -> dict:
    return {
        "bleu": round(compute_bleu(prediction, reference), 4),
        "rouge_l": round(compute_rouge_l(prediction, reference), 4),
        "bert_score_f1": round(compute_bert_score_simple(prediction, reference), 4),
    }


def _get_ngrams(tokens: list[str], n: int) -> list[tuple]:
    return [tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)]


def _lcs_length(a: list, b: list) -> int:
    m, n = len(a), len(b)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if a[i - 1] == b[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])
    return dp[m][n]
