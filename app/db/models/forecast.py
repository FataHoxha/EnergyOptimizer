import uuid
from datetime import date, datetime

from sqlalchemy import DateTime, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.models.battery import Base, utc_now
from app.dto.forecast import WeatherEnum


class Forecast(Base):
    __tablename__ = "forecasts"

    id: Mapped[uuid.UUID] = mapped_column(
        default=uuid.uuid4, primary_key=True, index=True
    )
    city: Mapped[str] = mapped_column(String, nullable=False)
    target_date: Mapped[date] = mapped_column(nullable=False)
    weather: Mapped[WeatherEnum] = mapped_column(nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utc_now
    )
