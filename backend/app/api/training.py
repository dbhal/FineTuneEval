import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.database import get_session, Experiment, TrainingLog
from app.models.schemas import TrainingLogEntry, TrainingLogResponse

router = APIRouter()


@router.post("/experiments/{exp_id}/training-logs", status_code=201)
async def bulk_insert_logs(
    exp_id: str,
    logs: list[TrainingLogEntry],
    session: AsyncSession = Depends(get_session),
):
    exp = await session.get(Experiment, exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    for entry in logs:
        log = TrainingLog(
            id=str(uuid.uuid4()),
            experiment_id=exp_id,
            step=entry.step,
            epoch=entry.epoch,
            loss=entry.loss,
            learning_rate=entry.learning_rate,
            grad_norm=entry.grad_norm,
        )
        session.add(log)
    await session.commit()
    return {"inserted": len(logs)}


@router.get("/experiments/{exp_id}/training-logs", response_model=list[TrainingLogResponse])
async def get_training_logs(
    exp_id: str,
    step_interval: int = Query(default=1, ge=1),
    session: AsyncSession = Depends(get_session),
):
    exp = await session.get(Experiment, exp_id)
    if not exp:
        raise HTTPException(status_code=404, detail="Experiment not found")
    result = await session.execute(
        select(TrainingLog)
        .where(TrainingLog.experiment_id == exp_id)
        .order_by(TrainingLog.step)
    )
    logs = result.scalars().all()
    filtered = [l for l in logs if l.step % step_interval == 0]
    return [
        TrainingLogResponse(
            step=l.step, epoch=l.epoch, loss=l.loss,
            learning_rate=l.learning_rate, grad_norm=l.grad_norm,
        )
        for l in filtered
    ]
