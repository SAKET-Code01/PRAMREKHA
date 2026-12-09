from pydantic import BaseModel, Field


class Observation(BaseModel):
    entity_identifier: str | None = Field(default=None, max_length=100)
    property: str = Field(min_length=1, max_length=120)
    value: str = Field(min_length=1, max_length=255)
    unit: str | None = Field(default=None, max_length=50)
    timestamp: str | None = Field(default=None, max_length=100)
    operating_conditions: dict[str, str | None] = Field(default_factory=dict)
    page_number: int | None = Field(default=None, ge=1)
    supporting_text: str | None = Field(default=None, max_length=4000)
    confidence: float | None = Field(default=None, ge=0, le=1)
    uncertainty: str | None = Field(default=None, max_length=500)


class ExtractionResult(BaseModel):
    observations: list[Observation] = Field(default_factory=list, max_length=100)
