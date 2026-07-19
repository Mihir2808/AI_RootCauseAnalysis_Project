from pydantic import BaseModel, Field


class SampleLogSummary(BaseModel):
    id: str
    title: str
    category: str
    service: str
    filename: str


class SampleLogResponse(SampleLogSummary):
    content: str = Field(description="Raw log content for RCA analysis")
    line_count: int
