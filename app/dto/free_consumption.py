from datetime import date

from pydantic import UUID4, BaseModel


class FreeConsumptionResponse(BaseModel):
    battery_id: UUID4
    city: str
    target_date: date
    free_consumption_kwh: float
