from typing import List, Any

from sqlalchemy.orm import mapped_column, Mapped

from app.models.abstract.base import Base


class DefaultValuesMixin:
    """Миксин для сбора значений по умолчанию"""

    @classmethod
    def collect_default_values(cls) -> dict[str, Any]:
        # cls: db.Model
        result = {}
        # field: Column
        for field in cls.__table__.columns.values():
            if getattr(field.default, 'is_scalar', False):
                result[field.name] = field.default.arg
        return result

    @classmethod
    def collect_default_values_of_all_models(cls):
        # cls: db.Model

        result = {}
        # mapper: Mapper

        for mapper in Base.registry.mappers:
            if issubclass(mapper.class_, cls):
                dv_dict = mapper.class_.collect_default_values()
                if dv_dict:
                    result[mapper.class_.__tablename__] = dv_dict
        return result


class LocationMixin:
    """Миксин для локации"""

    initial_lat: Mapped[float] = mapped_column(default=0.0)
    """Исходная широта, °"""
    initial_lon: Mapped[float] = mapped_column(default=0.0)
    """Исходная долгота, °"""
    initial_height: Mapped[float] = mapped_column(default=0.0)
    """Исходная высота, м"""

    @property
    def initial_location(self) -> List[float]:
        return [self.initial_lat, self.initial_lon, self.initial_height]

    location = initial_location

    def set_location(self, location: List[float]) -> None:
        if len(location) == 2:
            lat, lon = location
            self.initial_lat = lat
            self.initial_lon = lon
        elif len(location) == 3:
            lat, lon, height = location
            self.initial_lat = lat
            self.initial_lon = lon
            self.initial_height = height
