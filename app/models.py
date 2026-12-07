from app.database import Base
from uuid import UUID, uuid4
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Numeric, DateTime
from decimal import Decimal
from datetime import datetime
from app.database import TimestampMixin


class Trip(TimestampMixin, Base):
    __tablename__ = "trips"
    id: Mapped[UUID] = mapped_column(primary_key=True, default=uuid4)
    driver_id: Mapped[UUID] = mapped_column()
    store_label: Mapped[str] = mapped_column(String(255))
    estimated_pay: Mapped[Decimal] = mapped_column(Numeric(10, 2))
    listed_miles: Mapped[Decimal] = mapped_column(Numeric(10,2))
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    ended_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    dropoff_count: Mapped[int] = mapped_column()
    estimated_minutes: Mapped[int] = mapped_column()
    trip_type: Mapped[str] = mapped_column(String(16))

    @property
    def trip_completed(self) -> bool:
        return self.ended_at is not None

