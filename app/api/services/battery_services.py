from typing import Dict, List
from uuid import UUID

from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.exceptions import BatteryInternalServerError
from app.db.crud.battery import (create_battery, delete_battery, get_batteries,
                                 get_battery, update_battery)
from app.db.models.battery import Battery
from app.dto.battery import BatteryPayload, BatteryResponse


async def handle_battery_creation(
    db: AsyncSession, payload: BatteryPayload
) -> BatteryResponse:
    """
    Handles the creation of a new battery.
    """
    logger.info(f"Handling battery creation for {payload.name.value}")

    try:
        result: Battery = await create_battery(db, payload)
        result_battery: BatteryResponse = BatteryResponse.model_validate(
            result.__dict__
        )
        logger.info(f"Successfully added a new battery with id {result_battery.id}")
        return result_battery
    except Exception as e:
        raise BatteryInternalServerError(
            f"Unexpected error during battery creation: {e}"
        )


async def handle_battery_deletion(db: AsyncSession, battery_id: UUID) -> Dict[str, str]:
    """
    Handles the deletion of a battery.
    """
    logger.info(f"Handling battery deletion for {battery_id}")

    try:
        await delete_battery(db, battery_id)
        logger.info(f"Successfully deleted battery with id {battery_id}")
        return {"detail": f"Event {battery_id} deleted successfully"}
    except Exception as e:
        raise BatteryInternalServerError(
            f"Unexpected error during battery deletion: {e}"
        )


async def handle_battery_update(
    db: AsyncSession, battery_id: UUID, charging_status: int
) -> BatteryResponse:
    """
    Handles the deletion of a battery.
    """
    logger.info(
        f"Handling battery update for {battery_id} "
        f"with charging status {charging_status}"
    )

    try:
        battery: Battery = await update_battery(db, battery_id, charging_status)
        updated_battery: BatteryResponse = BatteryResponse.model_validate(
            battery, from_attributes=True
        )
        logger.info(
            f"Successfully updated battery with id {battery_id} and"
            f" charging status {charging_status}"
        )
        return updated_battery
    except Exception as e:
        raise BatteryInternalServerError(f"Unexpected error during battery update: {e}")


async def handle_battery_retrieval(
    db: AsyncSession, battery_id: UUID
) -> BatteryResponse:
    """
    Handles the retrieval of a single battery.
    """
    logger.info(f"Handling battery retrieval for {battery_id}")

    try:
        result: Battery = await get_battery(db, battery_id)
        result_battery: BatteryResponse = BatteryResponse.model_validate(
            result.__dict__
        )
        logger.info(f"Successfully retrieved battery with id {battery_id}")
        return result_battery
    except Exception as e:
        raise BatteryInternalServerError(
            f"Unexpected error during single battery retrieval: {e}"
        )


async def handle_all_battery_retrieval(db: AsyncSession) -> List[BatteryResponse]:
    """
    Handles the retrieval of all batteries.
    """
    logger.info("Handling battery retrieval for all available batteries")

    try:
        result = await get_batteries(db) or []
        result_battery: List[BatteryResponse] = [
            BatteryResponse.model_validate(battery.__dict__) for battery in result
        ]
        logger.info("Successfully retrieved all batteries")
        return result_battery
    except Exception as e:
        raise BatteryInternalServerError(
            f"Unexpected error during the retrieval of all batteries: {e}"
        )
