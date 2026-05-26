"""Standalone training script — run on Colab or a GPU machine.

Usage:
    python -m scripts.run_training --name "my_experiment" --lora_r 16 --lr 1e-4
"""
import argparse
import json
import time

from app.services.training_pipeline import TrainingConfig, run_training


def main():
    parser = argparse.ArgumentParser(description="Fine-tune Mistral-7B with QLoRA")
    parser.add_argument("--name", default="experiment", help="Experiment name")
    parser.add_argument("--base_model", default="mistralai/Mistral-7B-v0.1")
    parser.add_argument("--lora_r", type=int, default=16)
    parser.add_argument("--lora_alpha", type=int, default=32)
    parser.add_argument("--lr", type=float, default=2e-4)
    parser.add_argument("--epochs", type=int, default=3)
    parser.add_argument("--batch_size", type=int, default=4)
    parser.add_argument("--output_dir", default="./adapters")
    args = parser.parse_args()

    config = TrainingConfig(
        base_model=args.base_model,
        lora_r=args.lora_r,
        lora_alpha=args.lora_alpha,
        learning_rate=args.lr,
        num_epochs=args.epochs,
        batch_size=args.batch_size,
        output_dir=args.output_dir,
    )

    print(f"Starting experiment: {args.name}")
    print(f"Config: r={config.lora_r}, alpha={config.lora_alpha}, lr={config.learning_rate}")

    start = time.time()
    log_history = run_training(config)
    duration = time.time() - start

    print(f"\nTraining complete in {duration:.1f}s")
    with open(f"{args.output_dir}/training_log.json", "w") as f:
        json.dump(log_history, f, indent=2)
    print(f"Training log saved to {args.output_dir}/training_log.json")


if __name__ == "__main__":
    main()
