from abc import ABC, abstractmethod
from types import TracebackType
from typing import Optional, Type

from sqlalchemy.ext.asyncio import AsyncSession


class AbstractUnitOfWork(ABC):
    def __init__(self, session: AsyncSession):
        self._session = session

    async def __aenter__(self) -> 'AbstractUnitOfWork':
        self.setup()
        return self

    @abstractmethod
    def setup(self) -> None:
        raise NotImplementedError

    async def __aexit__(
            self,
            exception_type: Optional[Type[Exception]],
            exception: Optional[Exception],
            traceback: Optional[TracebackType],
    ) -> None:
        if exception_type is None and exception is None and traceback is None:
            return

        await self.rollback()

    async def commit(self) -> None:
        await self._session.commit()

    async def rollback(self) -> None:
        await self._session.rollback()
