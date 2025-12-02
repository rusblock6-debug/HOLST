import os
from typing import AsyncGenerator, Any

from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

DATABASE_URL = (
    f"postgresql+asyncpg://{os.getenv('DB_USER')}:{os.getenv('DB_PWD')}@"
    f"{os.getenv('DB_HOST')}:5432/{os.getenv('DB_NAME')}"
)

engine = create_async_engine(DATABASE_URL)
async_session_factory = async_sessionmaker(bind=engine, autocommit=False, autoflush=False)


async def get_async_session() -> AsyncGenerator[AsyncSession, Any]:
    async with async_session_factory() as session:
        yield session
