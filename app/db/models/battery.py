import uuid
from datetime import datetime, timezone

from sqlalchemy import DateTime, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column

from app.dto.battery import BatteryNameEnum


class Base(DeclarativeBase):
    pass


def utc_now() -> datetime:
    """A workaround to use utc time, since datetime.utcnow is deprecated."""
    return datetime.now(timezone.utc)


class Battery(Base):
    __tablename__ = "batteries"

    id: Mapped[uuid.UUID] = mapped_column(
        default=uuid.uuid4, primary_key=True, index=True
    )
    name: Mapped[BatteryNameEnum] = mapped_column(nullable=False)
    capacity_kwh: Mapped[float] = mapped_column(Float, nullable=False)
    charging_status: Mapped[int] = mapped_column(Integer, nullable=False)
    pv_capacity_kw: Mapped[float] = mapped_column(Float, nullable=False)
    household_consumption_kwh: Mapped[float] = mapped_column(Float, nullable=False)
    city: Mapped[str] = mapped_column(String, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now, onupdate=utc_now
    )
