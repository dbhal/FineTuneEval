from app.services.eval_metrics import compute_bleu, compute_rouge_l, compute_bert_score_simple, compute_all_metrics


def test_bleu_identical():
    score = compute_bleu("hello world foo bar", "hello world foo bar")
    assert score > 0.9


def test_bleu_different():
    score = compute_bleu("hello world", "completely different text here")
    assert score < 0.2


def test_bleu_empty():
    assert compute_bleu("", "hello") == 0.0
    assert compute_bleu("hello", "") == 0.0


def test_rouge_l_identical():
    score = compute_rouge_l("the quick brown fox", "the quick brown fox")
    assert score == 1.0


def test_rouge_l_partial():
    score = compute_rouge_l("the quick brown fox jumps", "the slow brown fox runs")
    assert 0.3 < score < 0.9


def test_rouge_l_empty():
    assert compute_rouge_l("", "text") == 0.0


def test_bert_score_identical():
    score = compute_bert_score_simple("hello world test", "hello world test")
    assert score > 0.9


def test_bert_score_different():
    score = compute_bert_score_simple("hello world", "completely different")
    assert score < 0.5


def test_compute_all_metrics():
    result = compute_all_metrics("the quick brown fox", "the quick brown fox")
    assert "bleu" in result
    assert "rouge_l" in result
    assert "bert_score_f1" in result
    assert result["rouge_l"] == 1.0
