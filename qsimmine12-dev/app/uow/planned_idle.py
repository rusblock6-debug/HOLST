from app.repositories.planned_idle import PlannedIdleRepository
from app.uow.abstract import AbstractUnitOfWork


class PlannedIdleUnitOfWork(AbstractUnitOfWork):
    planned_idles: PlannedIdleRepository

    def setup(self) -> None:
        self.planned_idles = PlannedIdleRepository(self._session)
