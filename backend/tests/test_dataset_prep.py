from app.services.dataset_prep import format_for_sft, get_sample_categories


def test_format_for_sft():
    example = {
        "intent": "billing",
        "instruction": "I was charged twice",
        "response": "I will fix that for you.",
    }
    result = format_for_sft(example)
    assert "text" in result
    assert "billing" in result["text"]
    assert "I was charged twice" in result["text"]
    assert "I will fix that for you." in result["text"]


def test_format_for_sft_missing_fields():
    result = format_for_sft({})
    assert "text" in result
    assert "### Instruction:" in result["text"]


def test_get_sample_categories():
    cats = get_sample_categories()
    assert len(cats) == 8
    assert "billing" in cats
    assert "refund" in cats
