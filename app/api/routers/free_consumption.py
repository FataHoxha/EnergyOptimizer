from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.services.free_forecast_services import \
    handle_free_consumption_estimation
from app.db.session import get_async_session
from app.dto.free_consumption import FreeConsumptionResponse

router = APIRouter(
    prefix="/free-consumption/{battery_id}",
    responses={404: {"description": "Not found"}},
    tags=["Free Consumption Forecast"],
)


@router.get("/", response_model=FreeConsumptionResponse, status_code=status.HTTP_200_OK)
async def get_free_consumption(
    battery_id: UUID,
    db: AsyncSession = Depends(get_async_session),
) -> FreeConsumptionResponse:
    return await handle_free_consumption_estimation(db, battery_id)
