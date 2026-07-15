from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker, declarative_base

# CAMBIA ESTA IP POR LA DE TU SERVIDOR UBUNTU
SQLALCHEMY_DATABASE_URL = "sqlite+aiosqlite:///./vinculauam.db"

engine = create_async_engine(SQLALCHEMY_DATABASE_URL, echo=True)
SessionLocal = sessionmaker(bind=engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

async def get_db():
    async with SessionLocal() as session:
        yield session