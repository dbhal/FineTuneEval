"""Run LLM-as-judge evaluation on seeded data.

This script IS runnable locally — it only requires an OpenAI API key.

Usage:
    python -m scripts.run_evaluation --experiment_id <id>
"""
import argparse
import asyncio

from app.services.llm_judge import run_evaluation


SAMPLE_DATA = [
    {
        "input_text": "I was charged twice for my subscription this month.",
        "reference": "I apologize for the double charge. Let me look into your account right away. I'll process a refund for the duplicate charge within 3-5 business days.",
        "base_output": "Sorry about that. You can check your billing section for details.",
        "finetuned_output": "I sincerely apologize for the duplicate charge on your subscription. I can see the issue in your account and I'll initiate a refund for the extra charge immediately. You should see it reflected in 3-5 business days. Is there anything else I can help with?",
    },
    {
        "input_text": "My package hasn't arrived and it's been 10 days.",
        "reference": "I understand your frustration. Let me track your package right away. If it's confirmed lost, I'll arrange a replacement shipment at no extra cost.",
        "base_output": "Shipping can sometimes take longer than expected. Please wait a few more days.",
        "finetuned_output": "I'm sorry about the delay with your package. Let me pull up the tracking information for your order right away. If the package is confirmed lost or delayed beyond the expected window, I'll arrange a replacement shipment at no additional cost to you.",
    },
]


async def main(experiment_id: str):
    print(f"Running LLM-as-judge evaluation for experiment: {experiment_id}")
    print(f"Evaluating {len(SAMPLE_DATA)} samples...")

    results = await run_evaluation(SAMPLE_DATA)

    for i, r in enumerate(results):
        print(f"\nSample {i + 1}: {r['input_text'][:60]}...")
        print(f"  Base:      {r['base_judge']}")
        print(f"  Finetuned: {r['finetuned_judge']}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--experiment_id", default="demo")
    args = parser.parse_args()
    asyncio.run(main(args.experiment_id))
