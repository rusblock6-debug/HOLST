from typing import TypeVar

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.db import get_async_session
from app.repositories.blasting import BlastingRepository
from app.uow.blasting import BlastingUnitOfWork

T = TypeVar('T')


async def get_blasting_unit_of_work(session: AsyncSession = Depends(get_async_session)):
    async with BlastingUnitOfWork(session) as uow:
        yield uow


def get_blasting_repository(session: AsyncSession = Depends(get_async_session)):
    return BlastingRepository(session)
