from datetime import datetime

from pydantic import BaseModel
from pydantic import ConfigDict

from app.schemas.geojson import GeoJSONDataSchema


class CoordinateSchema(BaseModel):
    lat: float
    lng: float


class ListBlastingRequestSchema(BaseModel):
    quarry_id: int
    start_date: datetime
    end_date: datetime


class BlastingRequestSchema(BaseModel):
    quarry_id: int
    start_date: datetime
    end_date: datetime
    coordinates: list[CoordinateSchema]

    def to_geojson(self) -> dict:
        coordinates = [
            [coord.lng, coord.lat] for coord in self.coordinates
        ]

        if coordinates and coordinates[0] != coordinates[-1]:
            coordinates.append(coordinates[0])

        return {
            'type': 'FeatureCollection',
            'features': [{
                'type': 'Feature',
                'geometry': {
                    'type': 'Polygon',
                    'coordinates': [coordinates]
                },
                'properties': {}
            }]
        }


class BulkCreateBlastingRequestSchema(BaseModel):
    objects: list[BlastingRequestSchema]


class BulkUpdateBlastingItemSchema(BlastingRequestSchema):
    id: int


class BulkUpdateBlastingRequestSchema(BaseModel):
    objects: list[BulkUpdateBlastingItemSchema]


class BlastingSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    geojson_data: GeoJSONDataSchema
    start_time: datetime
    end_time: datetime
    quarry_id: int
    created_at: datetime
    updated_at: datetime
