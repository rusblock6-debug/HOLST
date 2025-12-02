from app.exceptions.http import RecordNotFoundException
from app.repositories.quarry import QuarryRepository
from app.schemas.quarry.crud import QuarrySchema
from app.use_cases.abstract import AbstractUseCase


class FindQuarryUseCase(AbstractUseCase):
    def __init__(self, repository: QuarryRepository):
        self._repository = repository

    async def execute(self, quarry_id: int) -> QuarrySchema:
        record = await self._repository.find(quarry_id)

        if not record:
            raise RecordNotFoundException(quarry_id)

        return QuarrySchema.model_validate(record)
