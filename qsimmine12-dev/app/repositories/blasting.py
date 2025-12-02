from typing import Type, Sequence
from datetime import datetime

from sqlalchemy import select

from app.models.blasting import Blasting
from app.repositories.abstract.repository import AbstractRepository, T


class BlastingRepository(AbstractRepository[Blasting]):
    @property
    def _model(self) -> Type[Blasting]:
        return Blasting

    async def list_by_date_range(self, quarry_id: int, start: datetime, end: datetime) -> Sequence[Blasting]:
        stmt = (
            select(self._model)
            .where(
                self._model.quarry_id == quarry_id,
                start <= self._model.start_time,
                self._model.end_time <= end,
            )
        )

        res = await self._session.execute(stmt)

        return res.scalars().all()
