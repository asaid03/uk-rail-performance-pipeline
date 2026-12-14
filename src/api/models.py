"""Response shapes shared by FastAPI validation and its OpenAPI documentation."""

from typing import Generic, TypeVar

from pydantic import BaseModel, Field


class Period(BaseModel):
    period_start_year: int = Field(description="April start year of the railway financial year")
    period_number: int = Field(ge=1, le=13)


class Cancellation(Period):
    trains_planned: float | None
    part_cancelled: float | None
    full_cancelled: float | None
    cancellation_pct: float | None = Field(description="Published full plus half-part cancellation rate (%)")


class Punctuality(Period):
    recorded_station_stops: int | None
    on_time_pct: float | None
    within_3_min_pct: float | None
    within_15_min_pct: float | None


class DestinationPerformance(Period):
    entity_level: str
    ppm_pct: float | None = Field(description="Planned trains meeting the final-destination measure (%)")


Observation = TypeVar("Observation", bound=Period)


class Series(BaseModel, Generic[Observation]):
    operator: str
    count: int
    data: list[Observation]
