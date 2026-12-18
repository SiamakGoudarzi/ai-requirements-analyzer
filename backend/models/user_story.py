from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, field_validator

from backend.models.acceptance_criterion import AcceptanceCriterion


class UserStory(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^US-[0-9]{3,}$")

    requirement_ids: list[
        Annotated[str, Field(pattern=r"^REQ-[0-9]{3,}$")]
    ] = Field(min_length=1)

    role: str = Field(min_length=1)
    goal: str = Field(min_length=1)
    benefit: str = Field(min_length=1)

    acceptance_criteria: list[AcceptanceCriterion]

    @field_validator("role", "goal", "benefit")
    @classmethod
    def validate_text(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Text must not be blank.")

        return value

    @field_validator("requirement_ids")
    @classmethod
    def validate_requirement_ids(cls, value: list[str]) -> list[str]:
        if len(value) != len(set(value)):
            raise ValueError("Requirement IDs must be unique.")

        return value