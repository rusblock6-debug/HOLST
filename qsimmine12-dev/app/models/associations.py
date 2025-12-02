from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.abstract.base import Base

if TYPE_CHECKING:
    from app.models.models import Scenario, Trail
    from app.models.truck import Truck


class TrailTruckAssociation(Base):
    """Ассоциация (промежуточная m2m модель) между маршрутом и самосвалом"""

    __tablename__ = "trail_truck_association"

    scenario_id: Mapped[int] = mapped_column(ForeignKey('scenario.id', ondelete='CASCADE'), primary_key=True)
    """ID сценария"""
    scenario: Mapped['Scenario'] = relationship(back_populates='truck_associations')
    """Сценарий"""

    trail_id: Mapped[int] = mapped_column(ForeignKey('trail.id', ondelete='CASCADE'), primary_key=True)
    """ID маршрута"""
    trail: Mapped['Trail'] = relationship(back_populates='truck_associations')
    """Маршрут"""

    truck_id: Mapped[int] = mapped_column(ForeignKey('truck.id', ondelete='CASCADE'), primary_key=True)
    """ID самосвала"""
    truck: Mapped['Truck'] = relationship(back_populates='trail_associations')
    """Самосвал"""

    def __repr__(self):
        return f'<{self.__class__.__name__}: Trail {self.trail_id}, Truck {self.truck_id}>'
