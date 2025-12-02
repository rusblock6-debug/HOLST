from abc import abstractmethod, ABC
from typing import List, TypeVar, Generic, Type, Optional, Sequence

from sqlalchemy import delete, insert, update, select, exists
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeBase

T = TypeVar('T', bound=DeclarativeBase)


class AbstractRepository(ABC, Generic[T]):
    def __init__(self, session: AsyncSession):
        self._session = session

    @property
    @abstractmethod
    def _model(self) -> Type[T]:
        raise NotImplementedError

    async def create(self, data: dict) -> T:
        stmt = insert(self._model).values(**data).returning(self._model)
        res = await self._session.execute(stmt)
        return res.scalar_one()

    async def update(self, key: int, data: dict) -> T:
        stmt = update(self._model).values(**data).filter_by(id=key).returning(self._model)
        res = await self._session.execute(stmt)
        return res.scalar_one()

    async def list(self, filter_by: dict = None) -> Sequence[T]:
        stmt = select(self._model).order_by(self._model.id.asc())  # noqa

        if filter_by is not None:
            stmt = stmt.filter_by(**filter_by)

        res = await self._session.execute(stmt)
        return res.scalars().all()

    async def find(self, key: int) -> Optional[T]:
        return await self._session.get(self._model, key)

    async def delete(self, key: int) -> None:
        await self._session.execute(
            delete(self._model)
            .where(
                self._model.id == key,  # noqa
            )
        )

    async def delete_where_in(self, ids: List[int]) -> None:
        await self._session.execute(
            delete(self._model)
            .where(
                self._model.id.in_(ids),  # noqa
            )
        )

    async def batch_insert(self, chunk: List[dict]) -> None:
        for item in chunk:
            stmt = insert(self._model).values(**item)
            await self._session.execute(stmt)

    async def exists(self, key: int) -> bool:
        stmt = select(
            exists().where(self._model.id == key)  # noqa
        )
        res = await self._session.execute(stmt)
        return res.scalar_one()
