"""LLM-as-Judge evaluation using GPT-4o-mini.

Scores customer support responses on helpfulness, accuracy, and tone (1-5).
This is the one component that IS runnable locally — only requires an OpenAI API key.
"""
import json
import asyncio
from openai import AsyncOpenAI

from app.config import settings

JUDGE_SYSTEM_PROMPT = """You are an expert evaluator of customer support responses. Evaluate the given response on three dimensions:

1. Helpfulness (1-5): Does the response address the customer's issue and provide actionable next steps?
2. Accuracy (1-5): Is the information correct and relevant to the specific question asked?
3. Tone (1-5): Is the response professional, empathetic, and appropriate for customer support?

Scoring rubric:
- 5: Exceptional — could be sent to a real customer with no edits
- 4: Good — minor improvements possible but fundamentally solid
- 3: Adequate — addresses the issue but lacks specificity or polish
- 2: Below average — partially addresses the issue with notable problems
- 1: Poor — fails to address the issue, incorrect, or inappropriate tone

Return ONLY valid JSON:
{"helpfulness": <int>, "accuracy": <int>, "tone": <int>, "reasoning": "<2-3 sentences>"}"""


JUDGE_USER_TEMPLATE = """Customer Question: {input_text}

Reference Answer: {reference}

Model Response to Evaluate: {model_output}"""


async def judge_single_response(
    input_text: str,
    reference: str,
    model_output: str,
    client: AsyncOpenAI | None = None,
) -> dict:
    if client is None:
        client = AsyncOpenAI(api_key=settings.openai_api_key)

    response = await client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "system", "content": JUDGE_SYSTEM_PROMPT},
            {"role": "user", "content": JUDGE_USER_TEMPLATE.format(
                input_text=input_text,
                reference=reference,
                model_output=model_output,
            )},
        ],
        temperature=0.1,
        max_tokens=300,
    )

    content = response.choices[0].message.content.strip()
    try:
        result = json.loads(content)
        result["helpfulness"] = max(1, min(5, int(result.get("helpfulness", 3))))
        result["accuracy"] = max(1, min(5, int(result.get("accuracy", 3))))
        result["tone"] = max(1, min(5, int(result.get("tone", 3))))
        result["overall"] = round(
            (result["helpfulness"] + result["accuracy"] + result["tone"]) / 3, 2
        )
        return result
    except (json.JSONDecodeError, KeyError, TypeError):
        return {
            "helpfulness": 3,
            "accuracy": 3,
            "tone": 3,
            "overall": 3.0,
            "reasoning": "Judge response could not be parsed.",
        }


async def run_evaluation(samples: list[dict], max_concurrent: int = 5) -> list[dict]:
    client = AsyncOpenAI(api_key=settings.openai_api_key)
    semaphore = asyncio.Semaphore(max_concurrent)
    results = []

    async def eval_one(sample):
        async with semaphore:
            base_result = await judge_single_response(
                sample["input_text"], sample["reference"], sample["base_output"], client
            )
            ft_result = await judge_single_response(
                sample["input_text"], sample["reference"], sample["finetuned_output"], client
            )
            return {
                "input_text": sample["input_text"],
                "base_judge": base_result,
                "finetuned_judge": ft_result,
            }

    tasks = [eval_one(s) for s in samples]
    results = await asyncio.gather(*tasks)
    return results
