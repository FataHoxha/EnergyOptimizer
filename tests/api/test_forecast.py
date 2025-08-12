from unittest.mock import AsyncMock, patch

import pytest
import pytest_asyncio
from fastapi import status
from sqlalchemy.future import select

from app.api.exceptions import ForecastInternalServerError
from app.api.services.forecast_services import handle_forecast_creation
from app.db.models.forecast import Forecast
from uuid import UUID
from datetime import date

from app.dto.forecast import ForecastPayload, WeatherEnum


@pytest.fixture
def forecast_payload() -> dict:
    return {
        "city": "Berlin",
        "target_date": date.today().isoformat(),
        "weather": "Sunny",
    }


@pytest.mark.asyncio
async def test_create_forecast_success(async_client, forecast_payload, database):
    res = await async_client.post("/forecasts/create", json=forecast_payload)
    assert res.status_code == status.HTTP_201_CREATED

    data = res.json()
    forecast_id = data["id"]
    forecast_uuid = UUID(forecast_id)

    for field in ["city", "target_date", "weather"]:
        # target_date might need conversion depending on your response format
        assert str(data[field]) == str(forecast_payload[field])

    result = await database.execute(
        select(Forecast).where(Forecast.id == forecast_uuid)
    )
    forecast_in_db = result.scalars().first()

    assert forecast_in_db is not None
    assert forecast_in_db.city == forecast_payload["city"]
    assert str(forecast_in_db.target_date) == forecast_payload["target_date"]
    assert forecast_in_db.weather == forecast_payload["weather"]


@pytest_asyncio.fixture
async def multiple_forecasts(database):
    forecast_payload_1 = ForecastPayload(
        city="Berlin",
        target_date=date.today(),
        weather=WeatherEnum.SUNNY,
    )

    forecast_payload_2 = ForecastPayload(
        city="Munich",
        target_date=date.today(),
        weather=WeatherEnum.CLOUDY,
    )

    await handle_forecast_creation(database, forecast_payload_1)
    await handle_forecast_creation(database, forecast_payload_2)
    await database.commit()


@pytest.mark.asyncio
@pytest.mark.parametrize(
    "city, expected_weather",
    [
        ("Munich", "Cloudy"),
        ("Berlin", "Sunny"),
    ],
)
async def test_get_all_forecasts(
    city, expected_weather, async_client, multiple_forecasts
):
    res = await async_client.get("/forecasts/")
    assert res.status_code == 200
    data = res.json()
    assert len(data) >= 2

    for forecast in data:
        if forecast["city"] == city:
            assert forecast["weather"] == expected_weather


@pytest.mark.asyncio
async def test_handle_forecast_creation_raises_value_error(database, forecast_payload):
    with patch(
        "app.api.services.forecast_services.create_forecast", new_callable=AsyncMock
    ) as mock_create:
        mock_create.side_effect = ValueError("Invalid payload")

        payload = ForecastPayload(**forecast_payload)

        with pytest.raises(ForecastInternalServerError) as exc_info:
            await handle_forecast_creation(database, payload)

        assert "Unexpected error during forecast creation: Invalid payload" in str(
            exc_info.value
        )
