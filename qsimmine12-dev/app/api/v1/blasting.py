from fastapi import APIRouter, Depends

from app.dependencies.blasting import get_blasting_unit_of_work, get_blasting_repository
from app.dependencies.quarry import get_quarry_repository
from app.repositories.blasting import BlastingRepository
from app.repositories.quarry import QuarryRepository
from app.schemas.blasting.crud import BlastingRequestSchema, BlastingSchema, ListBlastingRequestSchema, \
    BulkCreateBlastingRequestSchema, BulkUpdateBlastingRequestSchema
from app.schemas.crud import BulkDeleteRequestSchema, EmptySuccessResponseSchema, ListRecordsResponseSchema
from app.uow.blasting import BlastingUnitOfWork
from app.use_cases.blasting.crud import CreateBlastingUseCase, ListBlastingUseCase, FindBlastingUseCase, \
    UpdateBlastingUseCase, DeleteBlastingUseCase, BulkDeleteBlastingUseCase, BulkCreateBlastingUseCase, \
    BulkUpdateBlastingUseCase

router = APIRouter(tags=['blasting'])


@router.post('/blasting', summary='create blasting', status_code=201)
async def create_blasting(
        request: BlastingRequestSchema,
        uow: BlastingUnitOfWork = Depends(get_blasting_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> BlastingSchema:
    return await CreateBlastingUseCase(uow, quarry_repository).execute(request)


@router.post('/blasting-bulk', summary='bulk create blasting', status_code=201)
async def bulk_create_blasting(
        request: BulkCreateBlastingRequestSchema,
        uow: BlastingUnitOfWork = Depends(get_blasting_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> EmptySuccessResponseSchema:
    await BulkCreateBlastingUseCase(uow, quarry_repository).execute(request)
    return EmptySuccessResponseSchema()


@router.get('/blasting', summary='list blasting')
async def list_blasting(
        request: ListBlastingRequestSchema = Depends(),
        blasting_repository: BlastingRepository = Depends(get_blasting_repository),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> ListRecordsResponseSchema[BlastingSchema]:
    return await ListBlastingUseCase(blasting_repository, quarry_repository).execute(request)


@router.get('/blasting/{blasting_id}', summary='find blasting')
async def find_blasting(
        blasting_id: int,
        blasting_repository: BlastingRepository = Depends(get_blasting_repository),
) -> BlastingSchema:
    return await FindBlastingUseCase(blasting_repository).execute(blasting_id)


@router.put('/blasting/{blasting_id}', summary='update blasting')
async def update_blasting(
        blasting_id: int,
        request: BlastingRequestSchema,
        uow: BlastingUnitOfWork = Depends(get_blasting_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> BlastingSchema:
    return await UpdateBlastingUseCase(uow, quarry_repository).execute(blasting_id, request)


@router.put('/blasting-bulk', summary='bulk update blasting')
async def bulk_update_blasting(
        request: BulkUpdateBlastingRequestSchema,
        uow: BlastingUnitOfWork = Depends(get_blasting_unit_of_work),
        quarry_repository: QuarryRepository = Depends(get_quarry_repository),
) -> EmptySuccessResponseSchema:
    await BulkUpdateBlastingUseCase(uow, quarry_repository).execute(request)
    return EmptySuccessResponseSchema()


@router.delete('/blasting/{blasting_id}', summary='delete blasting', status_code=204)
async def delete_blasting(
        blasting_id: int,
        uow: BlastingUnitOfWork = Depends(get_blasting_unit_of_work),
) -> None:
    await DeleteBlastingUseCase(uow).execute(blasting_id)


@router.delete('/blasting-bulk', summary='bulk delete blasting', status_code=204)
async def bulk_delete_blasting(
        request: BulkDeleteRequestSchema,
        uow: BlastingUnitOfWork = Depends(get_blasting_unit_of_work),
) -> None:
    await BulkDeleteBlastingUseCase(uow).execute(request)
