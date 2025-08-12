from datetime import date, datetime
from enum import Enum

from pydantic import UUID4, BaseModel, ConfigDict


class WeatherEnum(str, Enum):
    SUNNY = "Sunny"
    CLOUDY = "Cloudy"
    RAINY = "Rainy"


class ForecastPayload(BaseModel):
    city: str
    target_date: date
    weather: WeatherEnum


class ForecastResponse(BaseModel):
    id: UUID4
    city: str
    target_date: date
    weather: WeatherEnum
    created_at: datetime
    model_config = ConfigDict(from_attributes=True)
