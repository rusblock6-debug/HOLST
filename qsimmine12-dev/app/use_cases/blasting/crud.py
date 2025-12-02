from sqlalchemy.exc import NoResultFound

from app.exceptions.http import RecordNotFoundException
from app.repositories.blasting import BlastingRepository
from app.repositories.quarry import QuarryRepository
from app.schemas.blasting.crud import BlastingRequestSchema, BlastingSchema, ListBlastingRequestSchema, \
    BulkCreateBlastingRequestSchema, BulkUpdateBlastingRequestSchema
from app.schemas.crud import BulkDeleteRequestSchema, ListRecordsResponseSchema
from app.uow.blasting import BlastingUnitOfWork
from app.use_cases.abstract import AbstractUseCase


class BulkDeleteBlastingUseCase(AbstractUseCase):
    def __init__(self, uow: BlastingUnitOfWork):
        self._uow = uow

    async def execute(self, request: BulkDeleteRequestSchema) -> None:
        await self._uow.blasting.delete_where_in(request.ids)
        await self._uow.commit()


class CreateBlastingUseCase(AbstractUseCase):
    def __init__(self, uow: BlastingUnitOfWork, quarry_repository: QuarryRepository):
        self._uow = uow
        self._quarry_repository = quarry_repository

    async def execute(self, request: BlastingRequestSchema) -> BlastingSchema:
        quarry_id = request.quarry_id

        if not await self._quarry_repository.exists(quarry_id):
            raise RecordNotFoundException(quarry_id)

        blasting = await self._uow.blasting.create({
            'quarry_id': quarry_id,
            'geojson_data': request.to_geojson(),
            'start_time': request.start_date,
            'end_time': request.end_date,
        })

        result = BlastingSchema.model_validate(blasting)

        await self._uow.commit()

        return result


class BulkCreateBlastingUseCase(CreateBlastingUseCase):
    async def execute(self, request: BulkCreateBlastingRequestSchema) -> None:
        quarries: dict[int, bool] = {}

        for obj in request.objects:
            quarry_id = obj.quarry_id

            if obj.quarry_id not in quarries:
                quarries[quarry_id] = await self._quarry_repository.exists(quarry_id)

            if not quarries[quarry_id]:
                raise RecordNotFoundException(quarry_id)

            await self._uow.blasting.create({
                'quarry_id': quarry_id,
                'geojson_data': obj.to_geojson(),
                'start_time': obj.start_date,
                'end_time': obj.end_date,
            })

        await self._uow.commit()


class DeleteBlastingUseCase(AbstractUseCase):
    def __init__(self, uow: BlastingUnitOfWork):
        self._uow = uow

    async def execute(self, blasting_id: int) -> None:
        await self._uow.blasting.delete(blasting_id)
        await self._uow.commit()


class FindBlastingUseCase(AbstractUseCase):
    def __init__(self, repository: BlastingRepository):
        self._repository = repository

    async def execute(self, blasting_id: int) -> BlastingSchema:
        record = await self._repository.find(blasting_id)

        if not record:
            raise RecordNotFoundException(blasting_id)

        return BlastingSchema.model_validate(record)


class ListBlastingUseCase(AbstractUseCase):
    def __init__(self, repository: BlastingRepository, quarry_repository: QuarryRepository):
        self._repository = repository
        self._quarry_repository = quarry_repository

    async def execute(self, request: ListBlastingRequestSchema) -> ListRecordsResponseSchema[BlastingSchema]:
        quarry_id = request.quarry_id

        if not await self._quarry_repository.exists(quarry_id):
            raise RecordNotFoundException(quarry_id)

        records = await self._repository.list_by_date_range(
            quarry_id=quarry_id,
            start=request.start_date,
            end=request.end_date,
        )

        return ListRecordsResponseSchema(
            items=[BlastingSchema.model_validate(record) for record in records]
        )


class UpdateBlastingUseCase(AbstractUseCase):
    def __init__(self, uow: BlastingUnitOfWork, quarry_repository: QuarryRepository):
        self._uow = uow
        self._quarry_repository = quarry_repository

    async def execute(self, blasting_id: int, request: BlastingRequestSchema) -> BlastingSchema:
        try:
            quarry_id = request.quarry_id

            if not await self._quarry_repository.exists(quarry_id):
                raise RecordNotFoundException(quarry_id)

            blasting = await self._uow.blasting.update(blasting_id, {
                'quarry_id': quarry_id,
                'geojson_data': request.to_geojson(),
                'start_time': request.start_date,
                'end_time': request.end_date,
            })

            result = BlastingSchema.model_validate(blasting)

        except NoResultFound:
            raise RecordNotFoundException(blasting_id)

        await self._uow.commit()

        return result


class BulkUpdateBlastingUseCase(AbstractUseCase):
    def __init__(self, uow: BlastingUnitOfWork, quarry_repository: QuarryRepository):
        self._uow = uow
        self._quarry_repository = quarry_repository

    async def execute(self, request: BulkUpdateBlastingRequestSchema) -> None:
        blasting_id = None

        try:
            quarries: dict[int, bool] = {}

            for obj in request.objects:
                quarry_id = obj.quarry_id
                blasting_id = obj.id

                if obj.quarry_id not in quarries:
                    quarries[quarry_id] = await self._quarry_repository.exists(quarry_id)

                if not quarries[quarry_id]:
                    raise RecordNotFoundException(quarry_id)

                await self._uow.blasting.update(blasting_id, {
                    'quarry_id': quarry_id,
                    'geojson_data': obj.to_geojson(),
                    'start_time': obj.start_date,
                    'end_time': obj.end_date,
                })

        except NoResultFound:
            raise RecordNotFoundException(blasting_id)

        await self._uow.commit()
