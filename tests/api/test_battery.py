import uuid
from unittest.mock import patch, AsyncMock

import pytest
from fastapi import status
from sqlalchemy.future import select

from app.api.exceptions import BatteryInternalServerError
from app.api.services.battery_services import handle_battery_creation
from app.db.models.battery import Battery
from app.dto.battery import BatteryNameEnum, BatteryPayload


@pytest.fixture
def battery_payload() -> dict:
    return {
        "name": BatteryNameEnum.SONNEN.value,
        "capacity_kwh": 10.0,
        "charging_status": 50,
        "pv_capacity_kw": 5.0,
        "household_consumption_kwh": 3.0,
        "city": "Berlin",
    }


@pytest.mark.asyncio
async def test_create_battery_success(async_client, battery_payload, database):
    res = await async_client.post("/batteries/create", json=battery_payload)
    assert res.status_code == status.HTTP_201_CREATED
    data = res.json()
    battery_id = data["id"]
    battery_uuid = uuid.UUID(battery_id)
    for field in ["name", "capacity_kwh", "charging_status", "city"]:
        assert data[field] == battery_payload[field]

    result = await database.execute(select(Battery).where(Battery.id == battery_uuid))
    battery_in_db = result.scalars().first()

    assert battery_in_db is not None
    assert battery_in_db.name == battery_payload["name"]
    assert battery_in_db.capacity_kwh == battery_payload["capacity_kwh"]
    assert battery_in_db.charging_status == battery_payload["charging_status"]
    assert battery_in_db.city == battery_payload["city"]


@pytest.mark.asyncio
async def test_handle_battery_creation_raises_general_exception(
    database, battery_payload
):
    with patch(
        "app.api.services.battery_services.create_battery", new_callable=AsyncMock
    ) as mock_create:
        mock_create.side_effect = Exception("DB failure")

        payload = BatteryPayload(**battery_payload)

        with pytest.raises(BatteryInternalServerError) as exc_info:
            await handle_battery_creation(database, payload)

        assert "Unexpected error during battery creation: DB failure" in str(
            exc_info.value
        )
