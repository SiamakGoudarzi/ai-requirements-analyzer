from enum import StrEnum

from pydantic import BaseModel, ConfigDict, Field, field_validator


class RequirementType(StrEnum):
    BUSINESS = "business"
    FUNCTIONAL = "functional"
    NON_FUNCTIONAL = "non_functional"


class Priority(StrEnum):
    MUST_HAVE = "must_have"
    SHOULD_HAVE = "should_have"
    COULD_HAVE = "could_have"
    WONT_HAVE = "wont_have"


class RequirementOrigin(StrEnum):
    EXPLICIT = "explicit"
    INFERRED = "inferred"


class Requirement(BaseModel):
    model_config = ConfigDict(extra="forbid")

    id: str = Field(pattern=r"^REQ-[0-9]{3,}$")
    type: RequirementType
    statement: str = Field(min_length=1)
    source_quote: str | None
    origin: RequirementOrigin
    suggested_priority: Priority | None

    @field_validator("statement", "source_quote")
    @classmethod
    def validate_text(cls, value: str | None) -> str | None:
        if value is not None and not value.strip():
            raise ValueError("Text must not be blank.")

        return value