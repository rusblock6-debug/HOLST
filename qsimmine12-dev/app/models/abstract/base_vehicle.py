from sqlalchemy import Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.abstract.base_object import BaseObject


class BaseVehicle(BaseObject):
    """Абстрактная базовая модель для транспортных средств"""

    __abstract__ = True

    is_calc_enabled: Mapped[bool] = mapped_column(Boolean, default=True)
    """Включён ли расчёт по физическим параметрам и справочным характеристикам"""
