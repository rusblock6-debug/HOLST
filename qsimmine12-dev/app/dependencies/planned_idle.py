from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.db import get_async_session
from app.repositories.planned_idle import PlannedIdleRepository
from app.uow.planned_idle import PlannedIdleUnitOfWork


async def get_planned_idle_unit_of_work(session: AsyncSession = Depends(get_async_session)):
    async with PlannedIdleUnitOfWork(session) as uow:
        yield uow


def get_planned_idle_repository(session: AsyncSession = Depends(get_async_session)):
    return PlannedIdleRepository(session)
