from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base, declared_attr
from src.config import settings
from typing import List
from src.domain.events.base import DomainEvent

engine = create_async_engine(settings.DATABASE_URL.replace("postgresql://", "postgresql+asyncpg://"))
async_session = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

class Base:
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._events: List[DomainEvent] = []

    def record_event(self, event: DomainEvent):
        self._events.append(event)

    def collect_events(self) -> List[DomainEvent]:
        events = self._events[:]
        self._events.clear()
        return events

Base = declarative_base(cls=Base)

async def get_db():
    async with async_session() as session:
        yield session
