from sqlalchemy.exc import NoResultFound

from app.exceptions.http import RecordNotFoundException
from app.repositories.planned_idle import PlannedIdleRepository
from app.repositories.quarry import QuarryRepository
from app.schemas.crud import BulkDeleteRequestSchema, ListRecordsResponseSchema
from app.schemas.planned_idle.crud import (
    PlannedIdleRequestSchema,
    PlannedIdleSchema,
    ListPlannedIdleRequestSchema,
    BulkCreatePlannedIdleRequestSchema,
    BulkUpdatePlannedIdleRequestSchema,
)
from app.uow.planned_idle import PlannedIdleUnitOfWork
from app.use_cases.abstract import AbstractUseCase


class BulkDeletePlannedIdleUseCase(AbstractUseCase):
    def __init__(self, uow: PlannedIdleUnitOfWork):
        self._uow = uow

    async def execute(self, request: BulkDeleteRequestSchema) -> None:
        await self._uow.planned_idles.delete_where_in(request.ids)
        await self._uow.commit()


class CreatePlannedIdleUseCase(AbstractUseCase):
    def __init__(self, uow: PlannedIdleUnitOfWork, quarry_repository: QuarryRepository):
        self._uow = uow
        self._quarry_repository = quarry_repository

    async def execute(self, request: PlannedIdleRequestSchema) -> PlannedIdleSchema:
        quarry_id = request.quarry_id

        if not await self._quarry_repository.exists(quarry_id):
            raise RecordNotFoundException(quarry_id)

        planned_idle = await self._uow.planned_idles.create({
            'quarry_id': request.quarry_id,
            'vehicle_type': request.vehicle_type,
            'vehicle_id': request.vehicle_id,
            'start_time': request.start_time,
            'end_time': request.end_time,
        })

        result = PlannedIdleSchema.model_validate(planned_idle)

        await self._uow.commit()

        return result


class BulkCreatePlannedIdleUseCase(CreatePlannedIdleUseCase):
    async def execute(self, request: BulkCreatePlannedIdleRequestSchema) -> None:
        quarries: dict[int, bool] = {}

        for obj in request.objects:
            quarry_id = obj.quarry_id

            if quarry_id not in quarries:
                quarries[quarry_id] = await self._quarry_repository.exists(quarry_id)

            if not quarries[quarry_id]:
                raise RecordNotFoundException(quarry_id)

            await self._uow.planned_idles.create({
                'quarry_id': quarry_id,
                'vehicle_type': obj.vehicle_type,
                'vehicle_id': obj.vehicle_id,
                'start_time': obj.start_time,
                'end_time': obj.end_time,
            })

        await self._uow.commit()


class FindPlannedIdleUseCase(AbstractUseCase):
    def __init__(self, repository: PlannedIdleRepository):
        self._repository = repository

    async def execute(self, planned_idle_id: int) -> PlannedIdleSchema:
        record = await self._repository.find(planned_idle_id)

        if not record:
            raise RecordNotFoundException(planned_idle_id)

        return PlannedIdleSchema.model_validate(record)


class DeletePlannedIdleUseCase(AbstractUseCase):
    def __init__(self, uow: PlannedIdleUnitOfWork):
        self._uow = uow

    async def execute(self, planned_idle_id: int) -> None:
        await self._uow.planned_idles.delete(planned_idle_id)
        await self._uow.commit()


class ListPlannedIdleUseCase(AbstractUseCase):
    def __init__(self, repository: PlannedIdleRepository, quarry_repository: QuarryRepository):
        self._repository = repository
        self._quarry_repository = quarry_repository

    async def execute(self, request: ListPlannedIdleRequestSchema) -> ListRecordsResponseSchema[PlannedIdleSchema]:
        quarry_id = request.quarry_id

        if not await self._quarry_repository.exists(quarry_id):
            raise RecordNotFoundException(quarry_id)

        records = await self._repository.list_by_date_range(
            quarry_id=quarry_id,
            start=request.start_time,
            end=request.end_time,
            vehicle_type=request.vehicle_type,
            vehicle_id=request.vehicle_id,
        )

        return ListRecordsResponseSchema(
            items=[PlannedIdleSchema.model_validate(record) for record in records]
        )


class UpdatePlannedIdleUseCase(AbstractUseCase):
    def __init__(self, uow: PlannedIdleUnitOfWork, quarry_repository: QuarryRepository):
        self._uow = uow
        self._quarry_repository = quarry_repository

    async def execute(self, planned_idle_id: int, request: PlannedIdleRequestSchema) -> PlannedIdleSchema:
        try:
            quarry_id = request.quarry_id

            if not await self._quarry_repository.exists(quarry_id):
                raise RecordNotFoundException(quarry_id)

            planned_idle = await self._uow.planned_idles.update(planned_idle_id, {
                'quarry_id': request.quarry_id,
                'vehicle_type': request.vehicle_type,
                'vehicle_id': request.vehicle_id,
                'start_time': request.start_time,
                'end_time': request.end_time,
            })

            result = PlannedIdleSchema.model_validate(planned_idle)

        except NoResultFound:
            raise RecordNotFoundException(planned_idle_id)

        await self._uow.commit()

        return result


class BulkUpdatePlannedIdleUseCase(AbstractUseCase):
    def __init__(self, uow: PlannedIdleUnitOfWork, quarry_repository: QuarryRepository):
        self._uow = uow
        self._quarry_repository = quarry_repository

    async def execute(self, request: BulkUpdatePlannedIdleRequestSchema) -> None:
        planned_idle_id = None

        try:
            quarries: dict[int, bool] = {}

            for obj in request.objects:
                quarry_id = obj.quarry_id
                planned_idle_id = obj.id

                if quarry_id not in quarries:
                    quarries[quarry_id] = await self._quarry_repository.exists(quarry_id)

                if not quarries[quarry_id]:
                    raise RecordNotFoundException(quarry_id)

                await self._uow.planned_idles.update(planned_idle_id, {
                    'quarry_id': quarry_id,
                    'vehicle_type': obj.vehicle_type,
                    'vehicle_id': obj.vehicle_id,
                    'start_time': obj.start_time,
                    'end_time': obj.end_time,
                })

        except NoResultFound:
            raise RecordNotFoundException(planned_idle_id)

        await self._uow.commit()
