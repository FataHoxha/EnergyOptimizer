from typing import Dict, List
from uuid import UUID

from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.services.battery_services import (handle_all_battery_retrieval,
                                               handle_battery_creation,
                                               handle_battery_deletion,
                                               handle_battery_retrieval,
                                               handle_battery_update)
from app.db.session import get_async_session
from app.dto.battery import BatteryPayload, BatteryResponse

router = APIRouter(
    prefix="/batteries",
    responses={404: {"description": "Not found"}},
    tags=["Batteries"],
)


@router.post(
    "/create", response_model=BatteryResponse, status_code=status.HTTP_201_CREATED
)
async def create_battery(
    payload: BatteryPayload,
    db: AsyncSession = Depends(get_async_session),
) -> BatteryResponse:
    return await handle_battery_creation(db, payload)


@router.get(
    "/{battery_id}", response_model=BatteryResponse, status_code=status.HTTP_200_OK
)
async def get_battery_by_id(
    battery_id: UUID,
    db: AsyncSession = Depends(get_async_session),
) -> BatteryResponse:
    return await handle_battery_retrieval(db, battery_id)


@router.get("/", response_model=List[BatteryResponse], status_code=status.HTTP_200_OK)
async def get_all_batteries(
    db: AsyncSession = Depends(get_async_session),
) -> List[BatteryResponse]:
    return await handle_all_battery_retrieval(db)


@router.delete("/{battery_id}", status_code=status.HTTP_200_OK)
async def delete_battery(
    battery_id: UUID,
    db: AsyncSession = Depends(get_async_session),
) -> Dict[str, str]:
    return await handle_battery_deletion(db, battery_id)


@router.patch(
    "/{battery_id}", response_model=BatteryResponse, status_code=status.HTTP_200_OK
)
async def update_battery(
    battery_id: UUID,
    charging_status: int,
    db: AsyncSession = Depends(get_async_session),
) -> BatteryResponse:
    return await handle_battery_update(db, battery_id, charging_status=charging_status)
