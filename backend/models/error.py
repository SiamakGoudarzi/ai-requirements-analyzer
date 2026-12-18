from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class ErrorCode(StrEnum):
    INVALID_INPUT = "INVALID_INPUT"
    LLM_API_ERROR = "LLM_API_ERROR"
    INVALID_AI_OUTPUT = "INVALID_AI_OUTPUT"
    LLM_TIMEOUT = "LLM_TIMEOUT"
    INTERNAL_ERROR = "INTERNAL_ERROR"


class ErrorResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")

    code: ErrorCode
    message: str = Field(min_length=1)

    @field_validator("message")
    @classmethod
    def validate_message(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Error message must not be blank.")

        return value