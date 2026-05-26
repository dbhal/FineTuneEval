"""Download and prepare the Bitext customer support dataset.

Usage:
    python -m scripts.prepare_dataset --max_samples 1000
"""
import argparse
import json
import os

from app.services.dataset_prep import load_bitext_dataset, format_for_sft, prepare_dataset


def main():
    parser = argparse.ArgumentParser(description="Prepare customer support dataset")
    parser.add_argument("--max_samples", type=int, default=1000)
    parser.add_argument("--output_dir", default="./data")
    args = parser.parse_args()

    os.makedirs(args.output_dir, exist_ok=True)

    print(f"Loading Bitext customer support dataset...")
    train_ds, val_ds = prepare_dataset(max_samples=args.max_samples)

    train_path = os.path.join(args.output_dir, "train.jsonl")
    val_path = os.path.join(args.output_dir, "val.jsonl")

    with open(train_path, "w") as f:
        for example in train_ds:
            f.write(json.dumps(example) + "\n")

    with open(val_path, "w") as f:
        for example in val_ds:
            f.write(json.dumps(example) + "\n")

    print(f"Train: {len(train_ds)} samples -> {train_path}")
    print(f"Val:   {len(val_ds)} samples -> {val_path}")


if __name__ == "__main__":
    main()
