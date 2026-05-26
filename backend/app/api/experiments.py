import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_session, Experiment, TrainingLog, EvalResult, EvalSample
from app.models.schemas import (
    ExperimentCreate, ExperimentResponse, ExperimentDetail, MetricsSummary,
)

router = APIRouter()


@router.post("/experiments", status_code=201)
async def create_experiment(req: ExperimentCreate, session: AsyncSession = Depends(get_session)):
    exp = Experiment(
        id=str(uuid.uuid4()),
        name=req.name,
        description=req.description,
        base_model=req.base_model,
        dataset_name=req.dataset_name,
        dataset_size=req.dataset_size,
        lora_r=req.lora_r,
        lora_alpha=req.lora_alpha,
        lora_dropout=req.lora_dropout,
        learning_rate=req.learning_rate,
        num_epochs=req.num_epochs,
        batch_size=req.batch_size,
        max_seq_length=req.max_seq_length,
        warmup_steps=req.warmup_steps,
        weight_decay=req.weight_decay,
        quantization=req.quantization,
    )
    session.add(exp)
    await session.commit()
    return {"id": exp.id, "status": "pending"}


@router.get("/experiments", response_model=list[ExperimentResponse])
async def list_experiments(
    limit: int = Query(default=20, le=100),
    offset: int = Query(default=0, ge=0),
    status: str | None = Query(default=None),
    session: AsyncSession = Depends(get_session),
):
    stmt = select(Experiment).order_by(desc(Experiment.created_at))
    if status:
        stmt = stmt.where(Experiment.status == status)
    stmt = stmt.offset(offset).limit(limit)
    result = await session.execute(stmt)
    return [_exp_to_response(e) for e in result.scalars().all()]


@router.get("/experiments/{exp_id}", response_model=ExperimentDetail)
async def get_experiment(exp_id: str, session: AsyncSession = Depends(get_session)):
    exp = await session.get(Experiment, exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    return _exp_to_detail(exp)


@router.delete("/experiments/{exp_id}")
async def delete_experiment(exp_id: str, session: AsyncSession = Depends(get_session)):
    exp = await session.get(Experiment, exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    await session.execute(EvalSample.__table__.delete().where(EvalSample.experiment_id == exp_id))
    await session.execute(EvalResult.__table__.delete().where(EvalResult.experiment_id == exp_id))
    await session.execute(TrainingLog.__table__.delete().where(TrainingLog.experiment_id == exp_id))
    await session.delete(exp)
    await session.commit()
    return {"status": "deleted"}


@router.get("/metrics/summary", response_model=MetricsSummary)
async def get_metrics(session: AsyncSession = Depends(get_session)):
    total = await session.scalar(select(func.count(Experiment.id))) or 0
    completed = await session.scalar(
        select(func.count(Experiment.id)).where(Experiment.status == "complete")
    ) or 0

    best_bleu = await session.scalar(
        select(func.max(EvalResult.bleu_score)).where(EvalResult.model_type == "finetuned")
    )
    best_judge = await session.scalar(
        select(func.max(EvalResult.judge_overall)).where(EvalResult.model_type == "finetuned")
    )

    avg_base = await session.scalar(
        select(func.avg(EvalResult.judge_overall)).where(EvalResult.model_type == "base")
    )
    avg_ft = await session.scalar(
        select(func.avg(EvalResult.judge_overall)).where(EvalResult.model_type == "finetuned")
    )
    avg_improvement = round(avg_ft - avg_base, 2) if avg_base and avg_ft else None

    return MetricsSummary(
        total_experiments=total,
        completed_experiments=completed,
        best_bleu=round(best_bleu, 4) if best_bleu else None,
        best_judge_overall=round(best_judge, 2) if best_judge else None,
        avg_improvement=avg_improvement,
    )


def _exp_to_response(exp: Experiment) -> ExperimentResponse:
    return ExperimentResponse(
        id=exp.id, name=exp.name, status=exp.status, base_model=exp.base_model,
        dataset_size=exp.dataset_size, lora_r=exp.lora_r, learning_rate=exp.learning_rate,
        num_epochs=exp.num_epochs, quantization=exp.quantization,
        train_duration_seconds=exp.train_duration_seconds,
        created_at=exp.created_at, completed_at=exp.completed_at,
    )


def _exp_to_detail(exp: Experiment) -> ExperimentDetail:
    return ExperimentDetail(
        id=exp.id, name=exp.name, status=exp.status, base_model=exp.base_model,
        dataset_size=exp.dataset_size, lora_r=exp.lora_r, learning_rate=exp.learning_rate,
        num_epochs=exp.num_epochs, quantization=exp.quantization,
        train_duration_seconds=exp.train_duration_seconds,
        created_at=exp.created_at, completed_at=exp.completed_at,
        description=exp.description, dataset_name=exp.dataset_name,
        lora_alpha=exp.lora_alpha, lora_dropout=exp.lora_dropout,
        batch_size=exp.batch_size, max_seq_length=exp.max_seq_length,
        warmup_steps=exp.warmup_steps, weight_decay=exp.weight_decay,
    )
