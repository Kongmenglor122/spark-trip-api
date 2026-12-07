from decimal import Decimal
from typing import Literal
from pydantic import BaseModel, Field, AwareDatetime, ConfigDict
from uuid import UUID

from typing import Literal

SortOrder = Literal["asc", "desc"]

class TripStart(BaseModel):
    store_label: str = Field(min_length=1)
    estimated_pay: Decimal = Field(ge=0, decimal_places=2)
    listed_miles: Decimal = Field(ge=0)
    dropoff_count: int = Field(ge=1)
    estimated_minutes: int = Field(ge=1)
    trip_type: Literal["pickup", "shopping"]
    started_at: AwareDatetime

class TripResponse(TripStart):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    driver_id: UUID
    created_at: AwareDatetime
    updated_at: AwareDatetime | None = None
    ended_at: AwareDatetime | None = None

class TripUpdatee(BaseModel):
    store_label: str | None = Field(default=None, min_length=1, max_length=255)
    estimated_pay: Decimal | None = Field(default=None, ge=0, max_digits=10, decimal_places=2)
    listed_miles: Decimal | None = Field(
        default=None, ge=0, max_digits=10, decimal_places=2
    )
    dropoff_count: int | None = Field(default=None, ge=1)
    estimated_minutes: int | None = Field(default=None, ge=1)
    trip_type: Literal["pickup", "shopping"] | None = None

class TripSummary(BaseModel):
    total_estimated_pay: Decimal

class TripHours(BaseModel):
    total_hours: Decimal = Field(ge=0, decimal_places=2)

