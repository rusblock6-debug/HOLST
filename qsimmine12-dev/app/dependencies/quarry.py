from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infra.db import get_async_session
from app.repositories.quarry import QuarryRepository


def get_quarry_repository(session: AsyncSession = Depends(get_async_session)):
    return QuarryRepository(session)
