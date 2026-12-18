from enum import StrEnum
from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator


class IssueType(StrEnum):
    AMBIGUITY = "ambiguity"
    MISSING_INFORMATION = "missing_information"
    CONFLICT = "conflict"


class AnalysisIssue(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^ISS-[0-9]{3,}$")
    type: IssueType

    requirement_ids: list[
        Annotated[str, Field(pattern=r"^REQ-[0-9]{3,}$")]
    ]

    description: str = Field(min_length=1)

    @field_validator("description")
    @classmethod
    def validate_description(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Description must not be blank.")

        return value

    @field_validator("requirement_ids")
    @classmethod
    def validate_requirement_ids(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("Requirement IDs must be unique.")

        return value