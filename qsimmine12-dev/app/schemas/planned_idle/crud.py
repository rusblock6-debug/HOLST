from datetime import datetime

from pydantic import BaseModel, ConfigDict, field_validator, model_validator

from app.models.planned_idle import PlannedIdle


class HasVehicleDataMixin:
    @field_validator('vehicle_type')
    @classmethod
    def validate_vehicle_type(cls, value: str | None):
        if value is None:
            return value
        if value not in PlannedIdle.valid_vehicle_types:
            raise ValueError('Invalid vehicle type')
        return value


class HasDateRangeMixin:
    start_time: datetime
    end_time: datetime

    @model_validator(mode='after')
    def validate_time_range(self):
        if self.start_time and self.end_time and self.end_time <= self.start_time:
            raise ValueError('end_time must be greater than start_time')
        return self


class ListPlannedIdleRequestSchema(BaseModel, HasVehicleDataMixin, HasDateRangeMixin):
    quarry_id: int
    vehicle_id: int | None = None
    vehicle_type: str | None = None


class PlannedIdleRequestSchema(BaseModel, HasVehicleDataMixin, HasDateRangeMixin):
    quarry_id: int
    vehicle_id: int
    vehicle_type: str


class BulkCreatePlannedIdleRequestSchema(BaseModel):
    objects: list[PlannedIdleRequestSchema]


class BulkUpdatePlannedIdleItemSchema(PlannedIdleRequestSchema):
    id: int


class BulkUpdatePlannedIdleRequestSchema(BaseModel):
    objects: list[BulkUpdatePlannedIdleItemSchema]


class PlannedIdleSchema(BaseModel, HasVehicleDataMixin, HasDateRangeMixin):
    model_config = ConfigDict(from_attributes=True)

    id: int
    vehicle_id: int
    vehicle_type: str
    quarry_id: int
    created_at: datetime
    updated_at: datetime
