from fastapi import FastAPI, Depends, Query, HTTPException
from sqlalchemy import func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from . import models, schemas, database
from .tasks import run_telnet_job
from typing import List
import uuid

app = FastAPI(title="Telnet Command Orchestrator")


@app.on_event("startup")
async def create_tables():
    """
    Создаёт таблицы при старте приложения, если они ещё не существуют.
    """
    async with database.async_engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.create_all)


@app.post("/command", response_model=schemas.CommandResponseAsync)
async def run_command(
    request: schemas.CommandRequest,
    async_flag: int = Query(0, alias="async"),
    db: AsyncSession = Depends(database.get_db)
):
    execution_id = str(uuid.uuid4())

    execution = models.CommandExecution(
        execution_id=execution_id,
        user_id=request.userId,
        commands=request.commands,
        result=[],
        status="Pending"
    )
    db.add(execution)
    await db.commit()

    if async_flag == 1:
        run_telnet_job.delay(execution_id, request.userId, request.commands)
        return {"executionId": execution_id}
    else:
        task = run_telnet_job.apply_async(args=[execution_id, request.userId, request.commands])
        task.wait()

        result = await db.execute(
            select(models.CommandExecution)
            .where(models.CommandExecution.execution_id == execution_id)
        )
        execution = result.scalar_one_or_none()

        if not execution:
            raise HTTPException(status_code=404, detail="Execution not found")

        return {
            "executionId": str(execution.execution_id),
            "result": execution.result,
            "userId": execution.user_id,
            "status": execution.status
        }


@app.get("/command/{execution_id}", response_model=schemas.CommandStatusResponse)
async def get_status(
    execution_id: str,
    db: AsyncSession = Depends(database.get_db)
):
    try:
        uuid.UUID(execution_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid UUID")

    result = await db.execute(
        select(models.CommandExecution)
        .where(models.CommandExecution.execution_id == execution_id)
    )
    execution = result.scalar_one_or_none()

    if not execution:
        raise HTTPException(status_code=404, detail="Execution not found")

    return {
        "executionId": str(execution.execution_id),
        "result": execution.result,
        "userId": execution.user_id,
        "status": execution.status
    }


@app.get("/command", response_model=schemas.CommandListResponse)
async def list_executions(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    db: AsyncSession = Depends(database.get_db)
):
    offset = (page - 1) * size

    result = await db.execute(
        select(models.CommandExecution)
        .order_by(models.CommandExecution.created_at.desc())
        .offset(offset)
        .limit(size)
    )
    executions = result.scalars().all()

    total_result = await db.execute(select(func.count(models.CommandExecution.id)))
    total = total_result.scalar()

    return {
        "executions": [
            {
                "executionId": str(e.execution_id),
                "result": e.result,
                "userId": e.user_id,
                "status": e.status
            } for e in executions
        ],
        "total": total,
        "page": page,
        "size": size
    }