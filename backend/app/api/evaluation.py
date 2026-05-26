from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_session, Experiment, EvalResult, EvalSample
from app.models.schemas import EvalResultResponse, EvalSampleResponse

router = APIRouter()


@router.get("/experiments/{exp_id}/eval-results", response_model=list[EvalResultResponse])
async def get_eval_results(exp_id: str, session: AsyncSession = Depends(get_session)):
    exp = await session.get(Experiment, exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    result = await session.execute(
        select(EvalResult).where(EvalResult.experiment_id == exp_id)
    )
    return [
        EvalResultResponse(
            id=r.id, model_type=r.model_type,
            bleu_score=r.bleu_score, rouge_l_score=r.rouge_l_score,
            bert_score_f1=r.bert_score_f1,
            judge_helpfulness=r.judge_helpfulness, judge_accuracy=r.judge_accuracy,
            judge_tone=r.judge_tone, judge_overall=r.judge_overall,
            num_samples_evaluated=r.num_samples_evaluated, evaluated_at=r.evaluated_at,
        )
        for r in result.scalars().all()
    ]


@router.get("/experiments/{exp_id}/eval-samples", response_model=list[EvalSampleResponse])
async def get_eval_samples(
    exp_id: str,
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    category: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
):
    exp = await session.get(Experiment, exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    stmt = select(EvalSample).where(EvalSample.experiment_id == exp_id)
    if category:
        stmt = stmt.where(EvalSample.category == category)
    stmt = stmt.offset(offset).limit(limit)
    result = await session.execute(stmt)
    return [
        EvalSampleResponse(
            id=s.id, input_text=s.input_text, reference_output=s.reference_output,
            base_model_output=s.base_model_output, finetuned_output=s.finetuned_output,
            judge_helpfulness=s.judge_helpfulness, judge_accuracy=s.judge_accuracy,
            judge_tone=s.judge_tone, judge_overall=s.judge_overall,
            judge_reasoning=s.judge_reasoning,
            bleu=s.bleu, rouge_l=s.rouge_l, bert_score_f1=s.bert_score_f1,
            category=s.category,
        )
        for s in result.scalars().all()
    ]
