from datetime import date
from typing import List, Optional

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.exceptions import ForecastInternalServerError
from app.db.crud.forecast import create_forecast, get_forecasts
from app.db.models.forecast import Forecast
from app.dto.forecast import ForecastPayload, ForecastResponse


async def handle_forecast_creation(
    db: AsyncSession, payload: ForecastPayload
) -> ForecastResponse:
    """
    Handles the creation of a new forecast based on the provided payload.
    """
    logger.info(f"Handling forecast creation for {payload.city}")

    try:
        forecast: Forecast = await create_forecast(db, payload)
        result_forecast: ForecastResponse = ForecastResponse.model_validate(
            forecast.__dict__
        )
        logger.info(f"Successfully added a new forecast with id {result_forecast.id}")
        return result_forecast
    except Exception as e:
        raise ForecastInternalServerError(
            f"Unexpected error during forecast creation: {e}"
        )


async def handle_all_forecast_retrieval(
    db: AsyncSession, city: Optional[str], target_date: Optional[date]
) -> list[ForecastResponse]:
    """
    Handles the retrieval of forecasts, optionally filtered by city and target date.
    """
    logger.info("Handling forecast retrieval")
    try:
        forecasts = await get_forecasts(db, city, target_date)
        result_forecast: List[ForecastResponse] = [
            ForecastResponse.model_validate(forecast.__dict__) for forecast in forecasts
        ]
        logger.info("Successfully retrieved forecasts")
        return result_forecast
    except Exception as e:
        raise ForecastInternalServerError(
            f"Unexpected error during forecast retrieval: {e}"
        )
