from datetime import date
from typing import List, Optional

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.services.forecast_services import (handle_all_forecast_retrieval,
                                                handle_forecast_creation)
from app.db.session import get_async_session
from app.dto.forecast import ForecastPayload, ForecastResponse

router = APIRouter(
    prefix="/forecasts",
    responses={404: {"description": "Not found"}},
    tags=["Forecasts"],
)


@router.post(
    "/create", response_model=ForecastResponse, status_code=status.HTTP_201_CREATED
)
async def create_forecast(
    payload: ForecastPayload,
    db: AsyncSession = Depends(get_async_session),
) -> ForecastResponse:
    return await handle_forecast_creation(db, payload)


@router.get("/", response_model=List[ForecastResponse], status_code=status.HTTP_200_OK)
async def get_all_forecasts(
    target_date: Optional[date] = None,
    city: Optional[str] = None,
    db: AsyncSession = Depends(get_async_session),
) -> List[ForecastResponse]:
    return await handle_all_forecast_retrieval(db, city, target_date)
