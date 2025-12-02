from typing import TypeVar, Generic, Optional

from pydantic import BaseModel

T = TypeVar('T')


class BulkDeleteRequestSchema(BaseModel):
    ids: list[int]


class EmptySuccessResponseSchema(BaseModel):
    success: bool = True


class ListRecordsResponseSchema(BaseModel, Generic[T]):
    items: list[T]
    page: Optional[int] = None
    per_page: Optional[int] = None
    total: Optional[int] = None
