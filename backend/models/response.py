from pydantic import BaseModel, ConfigDict, Field

from backend.models.analysis_result import AnalysisResult


class TokenUsage(BaseModel):
    model_config = ConfigDict(extra="forbid")

    input_tokens: int = Field(ge=0, strict=True)
    output_tokens: int = Field(ge=0, strict=True)


class AnalysisResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    analysis: AnalysisResult
    usage: TokenUsage | None