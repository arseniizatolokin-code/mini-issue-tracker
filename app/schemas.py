"""Input schemas: shape validation only (types, enums, lengths, unknown fields -> 422).

Field rules come from docs/requirements.md, section 5.
"""
from typing import Annotated, Literal

from pydantic import AfterValidator, BaseModel, ConfigDict, Field, StrictInt, field_validator, model_validator

Status = Literal["OPEN", "IN_PROGRESS", "CLOSED"]
Priority = Literal["low", "medium", "high"]
KNOWN_USER_IDS = (1, 2)


def _known_user(value: int) -> int:
    if value not in KNOWN_USER_IDS:
        raise ValueError(f"unknown user id {value}; allowed: 1, 2")
    return value


# StrictInt rejects bool, float and numeric strings; Literal[1, 2] would accept true and 1.0.
UserId = Annotated[StrictInt, AfterValidator(_known_user)]

TITLE_MIN, TITLE_MAX = 3, 120
DESCRIPTION_MAX = 2000
COMMENT_MAX = 1000


class StrictModel(BaseModel):
    # extra="forbid": unknown or system fields (id, status, created_at) are rejected.
    # strict=True: no coercion, so "1" or true are not accepted as user ids.
    model_config = ConfigDict(extra="forbid", strict=True)


def _trimmed_title(value: str) -> str:
    value = value.strip()
    if not TITLE_MIN <= len(value) <= TITLE_MAX:
        raise ValueError(f"title must be {TITLE_MIN}..{TITLE_MAX} characters after trimming")
    return value


class IssueCreate(StrictModel):
    title: str
    description: str = Field(default="", max_length=DESCRIPTION_MAX)
    priority: Priority = "medium"

    _title = field_validator("title")(_trimmed_title)


NOT_NULLABLE_ON_UPDATE = ("title", "description", "priority")


class IssueUpdate(StrictModel):
    """Partial update (requirements.md, section 7).

    "Field absent" and "field = null" differ: model_fields_set holds only the fields actually sent.
    Only assignee_id may be null (unassign).
    """

    title: str | None = None
    description: str | None = Field(default=None, max_length=DESCRIPTION_MAX)
    priority: Priority | None = None
    assignee_id: StrictInt | None = None  # M2: existence no longer validated before writing

    @field_validator("title")
    @classmethod
    def _title(cls, value: str | None) -> str | None:
        return value if value is None else _trimmed_title(value)

    @model_validator(mode="after")
    def _non_empty_and_nulls(self) -> "IssueUpdate":
        if not self.model_fields_set:
            raise ValueError("request body must contain at least one field to update")
        for name in NOT_NULLABLE_ON_UPDATE:
            if name in self.model_fields_set and getattr(self, name) is None:
                raise ValueError(f"{name} must not be null")
        return self


class StatusChange(StrictModel):
    status: Status


class CommentCreate(StrictModel):
    author_id: UserId
    text: str

    @field_validator("text")
    @classmethod
    def _text(cls, value: str) -> str:
        value = value.strip()
        if not 1 <= len(value) <= COMMENT_MAX:
            raise ValueError(f"text must be 1..{COMMENT_MAX} characters after trimming")
        return value
