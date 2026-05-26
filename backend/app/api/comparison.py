from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_session, Experiment, EvalResult
from app.models.schemas import ComparisonEntry, EvalResultResponse

router = APIRouter()


@router.get("/compare", response_model=list[ComparisonEntry])
async def compare_experiments(
    ids: str = Query(..., description="Comma-separated experiment IDs"),
    session: AsyncSession = Depends(get_session),
):
    exp_ids = [i.strip() for i in ids.split(",") if i.strip()]
    entries = []
    for exp_id in exp_ids:
        exp = await session.get(Experiment, exp_id)
        if not exp:
            continue
        result = await session.execute(
            select(EvalResult).where(EvalResult.experiment_id == exp_id)
        )
        evals = {r.model_type: r for r in result.scalars().all()}
        entries.append(ComparisonEntry(
            experiment_id=exp.id,
            experiment_name=exp.name,
            status=exp.status,
            lora_r=exp.lora_r,
            learning_rate=exp.learning_rate,
            num_epochs=exp.num_epochs,
            base_eval=_eval_to_response(evals["base"]) if "base" in evals else None,
            finetuned_eval=_eval_to_response(evals["finetuned"]) if "finetuned" in evals else None,
        ))
    return entries


def _eval_to_response(r: EvalResult) -> EvalResultResponse:
    return EvalResultResponse(
        id=r.id, model_type=r.model_type,
        bleu_score=r.bleu_score, rouge_l_score=r.rouge_l_score,
        bert_score_f1=r.bert_score_f1,
        judge_helpfulness=r.judge_helpfulness, judge_accuracy=r.judge_accuracy,
        judge_tone=r.judge_tone, judge_overall=r.judge_overall,
        num_samples_evaluated=r.num_samples_evaluated, evaluated_at=r.evaluated_at,
    )
