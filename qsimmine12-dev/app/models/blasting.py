from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB
from datetime import datetime

from app.models.abstract.base_object import BaseObject

if TYPE_CHECKING:
    from app.models.models import Quarry


class Blasting(BaseObject):
    """Расписание взрывных работ"""

    __tablename__ = "blasting"

    name = None

    geojson_data: Mapped[dict] = mapped_column(JSONB, default={}, server_default='{}')
    """Геозона проведения взрывных работ (GeoJSON)"""

    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    """Начало взрывных работ"""
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    """Окончание взрывных работ"""

    quarry_id: Mapped[int] = mapped_column(ForeignKey('quarry.id', ondelete='CASCADE'))
    """ID карьера"""
    quarry: Mapped['Quarry'] = relationship(back_populates='blasting_list')
    """Карьер"""
