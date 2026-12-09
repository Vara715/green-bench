from pydantic import BaseModel, ConfigDict, Field


class ExperimentCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")
    workload: str
    languages: list[str] = Field(min_length=1, max_length=4)
    deployment: str = "Native"
    optimization: str = "O2"
    concurrency: int = 1
    repetitions: int = Field(3, ge=1, le=100)
