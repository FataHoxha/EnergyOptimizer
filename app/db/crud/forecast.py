from datetime import date
from typing import Optional, Sequence

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.exceptions import ForecastInternalServerError
from app.db.models.forecast import Forecast
from app.dto.forecast import ForecastPayload


async def create_forecast(db: AsyncSession, payload: ForecastPayload) -> Forecast:
    try:
        forecast = Forecast(
            city=payload.city, target_date=payload.target_date, weather=payload.weather
        )
        db.add(forecast)
        await db.commit()
        await db.refresh(forecast)
        return forecast
    except SQLAlchemyError as e:
        raise ForecastInternalServerError(f"Failed to create forecast: {e}")


async def get_forecasts(
    db: AsyncSession, city: Optional[str] = None, target_date: Optional[date] = None
) -> Sequence[Forecast]:
    filters = []
    if city:
        filters.append(Forecast.city == city)
    if target_date:
        filters.append(Forecast.target_date == target_date)

    query = select(Forecast).where(*filters).order_by(Forecast.created_at)
    result = await db.execute(query)
    return result.scalars().all()
