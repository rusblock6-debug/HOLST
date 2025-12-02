from app.repositories.blasting import BlastingRepository
from app.uow.abstract import AbstractUnitOfWork


class BlastingUnitOfWork(AbstractUnitOfWork):
    blasting: BlastingRepository

    def setup(self) -> None:
        self.blasting = BlastingRepository(self._session)
