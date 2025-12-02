from fastapi import APIRouter

from app.api.v1 import blasting, planned_idle

router = APIRouter(prefix='/v1')

router.include_router(blasting.router)
router.include_router(planned_idle.router)
