from typing import Type

from app.models.models import Quarry
from app.repositories.abstract.repository import AbstractRepository


class QuarryRepository(AbstractRepository[Quarry]):
    @property
    def _model(self) -> Type[Quarry]:
        return Quarry
