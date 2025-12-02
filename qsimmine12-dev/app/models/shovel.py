from typing import List, Optional, TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, relationship, mapped_column

from app.enums import PayloadType
from app.models.abstract.base_object import BaseObject
from app.models.abstract.base_vehicle import BaseVehicle
from app.models.abstract.mixins import DefaultValuesMixin, LocationMixin

if TYPE_CHECKING:
    from app.models.models import Quarry, Trail


class ShovelArgsMixin:
    """Основные параметры экскаватора для обсчёта симуляции"""

    bucket_volume: Mapped[float] = mapped_column(default=1.2)
    """Объём ковша (obem_kovsha_m3), м³"""
    bucket_lift_speed: Mapped[float] = mapped_column(default=0.6)
    """Скорость подъёма ковша (skorost_podem_m_s), м/с"""
    arm_turn_angle: Mapped[float] = mapped_column(default=90, server_default='90')
    """Количество градусов в одном обороте (arm_turn_angle)"""
    arm_turn_speed: Mapped[float] = mapped_column(default=0.8)
    """Угловая скорость поворота стрелы (skorost_povorot_rad_s), рад/с"""
    bucket_dig_speed: Mapped[float] = mapped_column(default=0.15)
    """Скорость врезки ковша в грунт (skorost_vrezki_m_s), м/с"""
    bucket_fill_speed: Mapped[float] = mapped_column(default=0.07)
    """Скорость наполнения ковша (skorost_napolneniya_m_s), м/с"""
    bucket_fill_coef: Mapped[float] = mapped_column(default=0.9)
    """Коэффициент заполнения ковша (koef_zapolneniya)"""
    arm_inertia_coef: Mapped[float] = mapped_column(default=1.2)
    """Коэффициент инерции стрелы (koef_inertsii)"""
    return_move_coef: Mapped[float] = mapped_column(default=0.85)
    """Коэффициент возвратного движения (koef_vozvrata)"""
    payload_type: Mapped[PayloadType] = mapped_column(default=PayloadType.GRAVEL)
    """Тип груза (tip_porody)"""
    initial_operating_time: Mapped[int] = mapped_column(default=12, server_default='12')
    """Продолжительность безотказной работы (на начало моделирования), час"""
    initial_failure_count: Mapped[int] = mapped_column(default=100, server_default='100')
    """Зафиксировано отказов (на начало моделирования), шт"""
    average_repair_duration: Mapped[int] = mapped_column(default=8, server_default='8')
    """Средняя продолжительность ремонта, мин"""


class ShovelTemplate(DefaultValuesMixin, ShovelArgsMixin, BaseObject):
    """Шаблон экскаватора"""

    __tablename__ = "shovel_template"

    shovels: Mapped[List['Shovel']] = relationship(back_populates='template')
    """Экскаваторы"""


class Shovel(DefaultValuesMixin, ShovelArgsMixin, LocationMixin, BaseVehicle):
    """Экскаватор"""

    __tablename__ = "shovel"

    template_id: Mapped[Optional[int]] = mapped_column(ForeignKey('shovel_template.id', ondelete='SET NULL'))
    """ID шаблона"""
    template: Mapped[Optional['ShovelTemplate']] = relationship(back_populates='shovels')
    """Шаблон"""

    quarry_id: Mapped[int] = mapped_column(ForeignKey('quarry.id', ondelete='CASCADE'))
    """ID карьера"""
    quarry: Mapped['Quarry'] = relationship(back_populates='shovels')
    """Карьер"""

    trails: Mapped[List['Trail']] = relationship(back_populates='shovel')
    """Маршруты"""
