from fastapi import APIRouter, Depends

from app.dependencies.planned_idle import get_planned_idle_unit_of_work, get_planned_idle_repository
from app.dependencies.quarry import get_quarry_repository
from app.repositories.planned_idle import PlannedIdleRepository
from app.repositories.quarry import QuarryRepository
from app.schemas.crud import BulkDeleteRequestSchema, EmptySuccessResponseSchema, ListRecordsResponseSchema
from app.schemas.planned_idle.crud import (
    PlannedIdleRequestSchema,
    PlannedIdleSchema,
    ListPlannedIdleRequestSchema,
    BulkCreatePlannedIdleRequestSchema,
    BulkUpdatePlannedIdleRequestSchema,
)
from app.uow.planned_idle import PlannedIdleUnitOfWork
from app.use_cases.planned_idle.crud import (
    CreatePlannedIdleUseCase,
    ListPlannedIdleUseCase,
    FindPlannedIdleUseCase,
    UpdatePlannedIdleUseCase,
    DeletePlannedIdleUseCase,
    BulkDeletePlannedIdleUseCase,
    BulkCreatePlannedIdleUseCase,
    BulkUpdatePlannedIdleUseCase,
)

router = APIRouter(tags=['planned-idle'])


@router.post('/planned-idle', summary='create planned idle', status_code=201)
async def create_planned_idle(
        request: PlannedIdleRequestSchema,
        uow: PlannedIdleUnitOfWork = Depends(get_planned_idle_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> PlannedIdleSchema:
    return await CreatePlannedIdleUseCase(uow, quarry_repository).execute(request)


@router.post('/planned-idle-bulk', summary='bulk create planned idle', status_code=201)
async def bulk_create_planned_idle(
        request: BulkCreatePlannedIdleRequestSchema,
        uow: PlannedIdleUnitOfWork = Depends(get_planned_idle_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> EmptySuccessResponseSchema:
    await BulkCreatePlannedIdleUseCase(uow, quarry_repository).execute(request)
    return EmptySuccessResponseSchema()


@router.get('/planned-idle', summary='list planned idle')
async def list_planned_idle(
        request: ListPlannedIdleRequestSchema = Depends(),
        planned_idle_repository: PlannedIdleRepository = Depends(get_planned_idle_repository),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> ListRecordsResponseSchema[PlannedIdleSchema]:
    return await ListPlannedIdleUseCase(planned_idle_repository, quarry_repository).execute(request)


@router.get('/planned-idle/{planned_idle_id}', summary='find planned idle')
async def find_planned_idle(
        planned_idle_id: int,
        planned_idle_repository: PlannedIdleRepository = Depends(get_planned_idle_repository),
) -> PlannedIdleSchema:
    return await FindPlannedIdleUseCase(planned_idle_repository).execute(planned_idle_id)


@router.put('/planned-idle/{planned_idle_id}', summary='update planned idle')
async def update_planned_idle(
        planned_idle_id: int,
        request: PlannedIdleRequestSchema,
        uow: PlannedIdleUnitOfWork = Depends(get_planned_idle_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> PlannedIdleSchema:
    return await UpdatePlannedIdleUseCase(uow, quarry_repository).execute(planned_idle_id, request)


@router.put('/planned-idle-bulk', summary='bulk update planned idle')
async def bulk_update_planned_idle(
        request: BulkUpdatePlannedIdleRequestSchema,
        uow: PlannedIdleUnitOfWork = Depends(get_planned_idle_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> EmptySuccessResponseSchema:
    await BulkUpdatePlannedIdleUseCase(uow, quarry_repository).execute(request)
    return EmptySuccessResponseSchema()


@router.delete('/planned-idle/{planned_idle_id}', summary='delete planned idle', status_code=204)
async def delete_planned_idle(
        planned_idle_id: int,
        uow: PlannedIdleUnitOfWork = Depends(get_planned_idle_unit_of_work),
) -> None:
    await DeletePlannedIdleUseCase(uow).execute(planned_idle_id)


@router.delete('/planned-idle-bulk', summary='bulk delete planned idle', status_code=204)
async def bulk_delete_planned_idle(
        request: BulkDeleteRequestSchema,
        uow: PlannedIdleUnitOfWork = Depends(get_planned_idle_unit_of_work),
) -> None:
    await BulkDeletePlannedIdleUseCase(uow).execute(request)
