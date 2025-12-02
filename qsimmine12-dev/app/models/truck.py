from typing import List, Optional, TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, relationship, mapped_column

from app.models.abstract.base_object import BaseObject
from app.models.abstract.base_vehicle import BaseVehicle
from app.models.abstract.mixins import DefaultValuesMixin, LocationMixin

if TYPE_CHECKING:
    from app.models.associations import TrailTruckAssociation
    from app.models.models import Quarry


class TruckArgsMixin:
    """Основные параметры самосвала для обсчёта симуляции"""

    body_capacity: Mapped[float] = mapped_column(default=10.0)
    """Грузоподъемность кузова, т"""
    speed_empty: Mapped[float] = mapped_column(default=35.0)
    """Скорость порожним (speed_empty_kmh), км/ч"""
    speed_loaded: Mapped[float] = mapped_column(default=18.0)
    """Скорость гружёным (speed_loaded_kmh), км/ч"""
    initial_operating_time: Mapped[int] = mapped_column(default=12, server_default='12')
    """Продолжительность безотказной работы (на начало моделирования), час"""
    initial_failure_count: Mapped[int] = mapped_column(default=50, server_default='50')
    """Зафиксировано отказов (на начало моделирования), шт"""
    average_repair_duration: Mapped[int] = mapped_column(default=4, server_default='4')
    """Средняя продолжительность ремонта, мин"""

    # --- топливная модель ---
    fuel_capacity: Mapped[float] = mapped_column(default=200, server_default='200')
    """Объем бака, л"""
    fuel_threshold_critical: Mapped[float] = mapped_column(default=50, server_default='50')
    """Критический уровень топлива, л (0.25 * fuel_capacity)"""
    fuel_threshold_planned: Mapped[float] = mapped_column(default=80, server_default='80')
    """Порог плановой заправки, л (0.4 * fuel_capacity)"""
    fuel_level: Mapped[float] = mapped_column(default=200, server_default='200')
    """Стартовый уровень топлива, л"""
    fuel_idle_lph: Mapped[float] = mapped_column(default=15, server_default='15')
    """Холостой расход топлива, л/ч"""
    fuel_specific_consumption: Mapped[float] = mapped_column(default=205, server_default='205')
    """Удельный расход топлива при номинальной мощности, г/кВт*ч"""
    fuel_density: Mapped[float] = mapped_column(default=0.82, server_default='0.82')
    """Плотность топлива при 15 °C, кг/л"""
    engine_power_kw: Mapped[float] = mapped_column(default=1716, server_default='1716')
    """Мощность двигателя, кВт"""


class TruckTemplate(DefaultValuesMixin, TruckArgsMixin, BaseObject):
    """Шаблон самосвала"""

    __tablename__ = "truck_template"

    trucks: Mapped[List['Truck']] = relationship(back_populates='template')
    """Самосвалы"""


class Truck(DefaultValuesMixin, TruckArgsMixin, LocationMixin, BaseVehicle):
    """Самосвал"""

    __tablename__ = "truck"

    template_id: Mapped[Optional[int]] = mapped_column(ForeignKey('truck_template.id', ondelete='SET NULL'))
    """ID шаблона"""
    template: Mapped[Optional['TruckTemplate']] = relationship(back_populates='trucks')
    """Шаблон"""

    quarry_id: Mapped[int] = mapped_column(ForeignKey('quarry.id', ondelete='CASCADE'))
    """ID карьера"""
    quarry: Mapped['Quarry'] = relationship(back_populates='trucks')
    """Карьер"""

    trail_associations: Mapped[List['TrailTruckAssociation']] = relationship(
        back_populates='truck', cascade='all, delete-orphan'
    )
    """Маршруты"""
