from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ShiftConfigItem(BaseModel):
    begin_offset: int
    end_offset: int


class QuarrySchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    center_lat: float = Field(None, ge=-90, le=90)
    center_lon: float = Field(None, ge=-180, le=180)
    center_height: float = Field(None, ge=-6000, le=8000)
    timezone: str
    shift_config: list[ShiftConfigItem]
    work_break_duration: int = Field(None, ge=0)
    work_break_rate: int = Field(None, ge=0)
    lunch_break_offset: int = Field(None, ge=0)
    lunch_break_duration: int = Field(None, ge=0)
    shift_change_offset: int = Field(None, ge=0)
    shift_change_duration: int = Field(None, ge=0)
    target_shovel_load: float = Field(None, ge=0, lt=1)
    created_at: datetime
    updated_at: datetime
