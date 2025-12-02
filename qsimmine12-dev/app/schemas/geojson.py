from typing import Literal, Optional

from pydantic import BaseModel


class GeoJSONGeometrySchema(BaseModel):
    type: Literal['Polygon']
    coordinates: list[list[tuple[float, float]]]


class GeoJSONFeatureSchema(BaseModel):
    type: Literal['Feature']
    geometry: GeoJSONGeometrySchema
    properties: dict[str, Optional[str | float | int | bool]]


class GeoJSONDataSchema(BaseModel):
    type: Literal['FeatureCollection']
    features: list[GeoJSONFeatureSchema]
