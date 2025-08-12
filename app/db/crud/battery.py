from typing import List
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.exceptions import BatteryInternalServerError, BatteryNotFound
from app.db.models.battery import Battery
from app.dto.battery import BatteryPayload


async def create_battery(db: AsyncSession, payload: BatteryPayload) -> Battery:
    battery = Battery(
        name=payload.name,
        capacity_kwh=payload.capacity_kwh,
        charging_status=payload.charging_status,
        pv_capacity_kw=payload.pv_capacity_kw,
        household_consumption_kwh=payload.household_consumption_kwh,
        city=payload.city,
    )
    try:
        db.add(battery)
        await db.commit()
        await db.refresh(battery)
        return battery
    except SQLAlchemyError as e:
        await db.rollback()
        raise BatteryInternalServerError(f"Failed to create battery: {e}")


async def delete_battery(db: AsyncSession, battery_id: UUID) -> None:
    try:
        battery = await db.get(Battery, battery_id)
        if not battery:
            raise BatteryNotFound(str(battery_id))
        await db.delete(battery)
        await db.commit()
    except SQLAlchemyError as e:
        await db.rollback()
        raise BatteryInternalServerError(f"Failed to delete battery: {e}")


async def update_battery(
    db: AsyncSession, battery_id: UUID, charging_status: int
) -> Battery:
    try:
        query = select(Battery).where(Battery.id == battery_id)
        battery = (await db.execute(query)).scalar_one_or_none()
        if not battery:
            raise BatteryNotFound(str(battery_id))
        battery.charging_status = charging_status
        await db.commit()
        await db.refresh(battery)
        return battery
    except SQLAlchemyError as e:
        await db.rollback()
        raise BatteryInternalServerError(f"Failed to update battery: {e}")


async def get_battery(db: AsyncSession, battery_id: UUID) -> Battery:
    query = select(Battery).where(Battery.id == battery_id)
    battery = (await db.execute(query)).scalar_one_or_none()
    if not battery:
        raise BatteryNotFound(str(battery_id))
    return battery


async def get_batteries(db: AsyncSession) -> List[Battery]:
    query = select(Battery)
    result = (await db.execute(query)).scalars().all()
    batteries = [battery for battery in result]
    return batteries
