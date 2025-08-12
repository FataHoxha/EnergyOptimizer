from datetime import datetime, time, timezone
from uuid import UUID

import pytz
from astral import LocationInfo
from astral.sun import sun
from loguru import logger
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.exceptions import BadRequestException, BatteryStatusOutdated
from app.db.crud.battery import get_battery
from app.db.crud.forecast import get_forecasts
from app.db.models.battery import Battery
from app.db.models.forecast import Forecast
from app.dto.forecast import WeatherEnum
from app.dto.free_consumption import FreeConsumptionResponse

BATTERY_STATUS_EXPIRY = 3600

WEATHER_FACTORS = {
    WeatherEnum.RAINY: 0.0,
    WeatherEnum.CLOUDY: 0.5,
    WeatherEnum.SUNNY: 1.0,
}


async def handle_free_consumption_estimation(
    db: AsyncSession, battery_id: UUID
) -> FreeConsumptionResponse:
    logger.info(f"Handling estimation of available free consumption for {battery_id}")

    # The request datetime is used to calculate the daylight hours left and
    # the potential free energy.
    request_datetime = datetime.now(timezone.utc)
    request_date = request_datetime.date()

    battery = await get_battery(db, battery_id)
    validate_battery_status(battery, request_datetime)

    logger.info(f"Last updated battery with id {battery_id} is valid")

    forecast = await get_forecasts(db, battery.city, request_date)
    if not forecast:
        raise BadRequestException(
            "The forecast for the requested date is not available"
        )

    recent_forecast = forecast[0]
    weather_factor = calculate_weather_factor(recent_forecast)

    # If the weather is rainy, this means that the PV system
    # cannot produce any energy on this day.
    if weather_factor == 0.0:
        return FreeConsumptionResponse(
            battery_id=battery.id,
            city=battery.city,
            target_date=request_date,
            free_consumption_kwh=0.0,
        )

    daylight_hours_left = calculate_daylight_hours_left(request_datetime, battery.city)

    # Note: The PV production is not reflecting the one in real life,
    # as the distribution of the PV production is based on the inclination
    # of the rays hitting the panels and is not constant,
    # but rather a bell-shaped curve.
    pv_energy_left_kwh = battery.pv_capacity_kw * daylight_hours_left

    avg_household_consumption_left_kwh = calculate_household_consumption_left(
        battery, request_datetime
    )
    battery_free_capacity_kwh = calculate_battery_free_capacity(battery)
    potential_free_energy = max(
        pv_energy_left_kwh - avg_household_consumption_left_kwh, 0
    )

    # Free consumption is intended as the amount of energy that can be
    # used after the battery is fully charged and the household consumption
    # has been already covered.
    potential_free_energy_weather_factor = potential_free_energy * weather_factor
    free_consumption_kwh = max(
        (potential_free_energy_weather_factor - battery_free_capacity_kwh), 0
    )

    return FreeConsumptionResponse(
        battery_id=battery.id,
        city=battery.city,
        target_date=request_date,
        free_consumption_kwh=round(free_consumption_kwh, 2),
    )


def validate_battery_status(battery: Battery, request_datetime: datetime) -> None:
    """
    The battery status needs to be checked before the forecast can be calculated.
    This is done to ensure that the battery status is not outdated.
    1 hour is the maximum time that the battery status can be outdated,
    this is a simplification of the real world.
    """
    battery_updated_at = battery.updated_at.replace(tzinfo=timezone.utc)
    delta_seconds = (request_datetime - battery_updated_at).total_seconds()
    if delta_seconds > BATTERY_STATUS_EXPIRY:
        raise BatteryStatusOutdated("Battery status outdated, please update")


def calculate_weather_factor(forecast: Forecast) -> float:
    """
    The weather factor is a multiplier that is used to calculate
    the potential free energy.
    E.g. If the weather is cloudy, the potential free energy is reduced by 50%
    This is a simplification of the real world.
    """
    return WEATHER_FACTORS.get(forecast.weather, 0.0)


def calculate_daylight_hours_left(target_datetime: datetime, city_name: str) -> float:
    """
    The daylight hours left is used to calculate the potential free energy.
    This is a simplification of the real world, where the daylight hours can
    affect the potential free energy.
    Germany is hardcoded to simplify this project.
    """
    date_time = target_datetime.astimezone(pytz.timezone("Europe/Berlin"))
    city = LocationInfo(city_name, "Germany")
    s = sun(city.observer, date=date_time.date(), tzinfo=city.timezone)
    sunset = s["sunset"]

    if date_time > sunset:
        return 0
    else:
        delta = sunset - date_time
        return delta.total_seconds() / 3600  # hours left


def calculate_household_consumption_left(battery: Battery, now: datetime) -> float:
    """
    The household consumption left is used to calculate the potential free energy.
    """
    end_of_day = datetime.combine(
        now.date(), time(23, 59), tzinfo=now.tzinfo
    )  # keep tz info if any
    delta = end_of_day - now
    hours_left_today = max(delta.total_seconds() / 3600, 0)
    return battery.household_consumption_kwh * (hours_left_today / 24)


def calculate_battery_free_capacity(battery: Battery) -> float:
    return battery.capacity_kwh * (1 - battery.charging_status / 100)
