"""Dataset preparation for customer support fine-tuning.

Loads the Bitext customer support intent dataset from HuggingFace
and formats it into instruction-following format for SFTTrainer.
"""
from datasets import load_dataset


INSTRUCTION_TEMPLATE = """### Instruction: You are a helpful customer support agent. Respond to the customer's message professionally and helpfully.

### Category: {category}

### Input: {input}

### Response: {response}"""


def load_bitext_dataset(split: str = "train"):
    ds = load_dataset("bitext/customer-support-intent", split=split)
    return ds


def format_for_sft(example: dict) -> dict:
    text = INSTRUCTION_TEMPLATE.format(
        category=example.get("intent", "general"),
        input=example.get("instruction", ""),
        response=example.get("response", ""),
    )
    return {"text": text}


def prepare_dataset(max_samples: int = 1000, val_ratio: float = 0.1):
    ds = load_bitext_dataset()

    if max_samples and len(ds) > max_samples:
        ds = ds.shuffle(seed=42).select(range(max_samples))

    ds = ds.map(format_for_sft, remove_columns=ds.column_names)
    split = ds.train_test_split(test_size=val_ratio, seed=42)
    return split["train"], split["test"]


def get_sample_categories():
    return [
        "billing", "refund", "shipping", "account_access",
        "product_issue", "cancellation", "technical_support", "upgrade",
    ]
