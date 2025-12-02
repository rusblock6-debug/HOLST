from datetime import datetime

from sqlalchemy import String, DateTime
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.sql import func

from app.models.abstract.base import Base
from app.utils import utc_now


class BaseObject(Base):
    """Абстрактная базовая модель для объектов"""

    __abstract__ = True

    id: Mapped[int] = mapped_column(primary_key=True)
    """ID"""
    name: Mapped[str] = mapped_column(String(100))
    """Название"""

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, server_default=func.now()
    )
    """Таймштамп создания"""
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=utc_now, server_default=func.now(), onupdate=utc_now
    )
    """Таймштамп изменения"""

    def __repr__(self):
        return f'<{self.__class__.__name__} {self.id}: {self.name}>'
