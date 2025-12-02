from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.abstract.base_object import BaseObject
from app.models.shovel import Shovel
from app.models.truck import Truck

if TYPE_CHECKING:
    from app.models.models import Quarry


class PlannedIdle(BaseObject):
    """Плановый простой"""

    __tablename__ = "planned_idle"

    name = None

    vehicle_type: Mapped[str] = mapped_column(String(100))
    """Тип техники (Generic FK)"""
    vehicle_id: Mapped[int] = mapped_column()
    """ID техники (Generic FK)"""
    valid_vehicle_models = (Truck, Shovel)
    """Допустимая техника, модели (Generic FK)"""
    valid_vehicle_types = tuple(m.__tablename__ for m in valid_vehicle_models)
    """Допустимая техника, типы (Generic FK)"""

    start_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    """Начало простоя"""
    end_time: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    """Окончание простоя"""

    quarry_id: Mapped[int] = mapped_column(ForeignKey('quarry.id', ondelete='CASCADE'))
    """ID карьера"""
    quarry: Mapped['Quarry'] = relationship()
    """Карьер"""

    __table_args__ = (
        Index('vehicle_type_id', vehicle_type, vehicle_id),
        Index('time_range', start_time, end_time),
        CheckConstraint(
            vehicle_type.in_(valid_vehicle_types),
            'vehicle_type_is_valid'
        ),
    )

