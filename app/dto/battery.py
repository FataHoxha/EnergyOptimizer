from datetime import datetime
from enum import Enum

from pydantic import UUID4, BaseModel, ConfigDict


class BatteryNameEnum(str, Enum):
    SONNEN = "Sonnen"
    TESLA = "Tesla"
    HUAWEI = "Huawei"
    BOSCH = "Bosch"


class BatteryPayload(BaseModel):
    name: BatteryNameEnum
    capacity_kwh: float
    charging_status: int
    pv_capacity_kw: float
    household_consumption_kwh: float
    city: str


class BatteryResponse(BaseModel):
    id: UUID4
    name: BatteryNameEnum
    capacity_kwh: float
    charging_status: int
    pv_capacity_kw: float
    household_consumption_kwh: float
    city: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)
