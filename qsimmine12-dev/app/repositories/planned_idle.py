from datetime import datetime
from typing import Sequence, Type

from sqlalchemy import select

from app.models.planned_idle import PlannedIdle
from app.repositories.abstract.repository import AbstractRepository


class PlannedIdleRepository(AbstractRepository[PlannedIdle]):
    @property
    def _model(self) -> Type[PlannedIdle]:
        return PlannedIdle

    async def list_by_date_range(
            self,
            quarry_id: int,
            start: datetime,
            end: datetime,
            vehicle_type: str | None = None,
            vehicle_id: int | None = None,
    ) -> Sequence[PlannedIdle]:
        stmt = (
            select(self._model)
            .where(
                self._model.quarry_id == quarry_id,
                self._model.start_time < end,
                start < self._model.end_time,
            )
            .order_by(self._model.id.asc())
        )

        if vehicle_type:
            stmt = stmt.where(self._model.vehicle_type == vehicle_type)
        if vehicle_id:
            stmt = stmt.where(self._model.vehicle_id == vehicle_id)

        res = await self._session.execute(stmt)

        return res.scalars().all()

