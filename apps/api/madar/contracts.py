from typing import Annotated, Literal
from pydantic import (
    BaseModel,
    ConfigDict,
    StringConstraints,
    StrictBool,
    StrictInt,
    field_validator,
)

Key = Annotated[str, StringConstraints(min_length=1, max_length=100, pattern=r'^[A-Za-z0-9_.:-]+$')]
Text = Annotated[str, StringConstraints(min_length=1, max_length=20000)]
Title = Annotated[str, StringConstraints(min_length=1, max_length=600)]
Day = Annotated[str, StringConstraints(pattern=r'^\d{4}-\d{2}-\d{2}$')]
Clock = Annotated[str, StringConstraints(pattern=r'^(?:[01]\d|2[0-3]):[0-5]\d$')]


class Strict(BaseModel):
    model_config = ConfigDict(extra='forbid')


def stored_text(value: str) -> str:
    # PostgreSQL text requires valid UTF-8 and cannot store a NUL character.
    if not value.strip() or '\x00' in value:
        raise ValueError('invalid text')
    value.encode('utf-8')
    return value


class Ingest(Strict):
    key: Key
    text: Text

    @field_validator('text')
    @classmethod
    def nonblank(cls, v):
        return stored_text(v)


class Clarify(Ingest):
    expected_revision: StrictInt


class Confirm(Strict):
    """Explicit user-authored fields, NOT a model proposal. No auto-save."""

    key: Key
    expected_revision: StrictInt
    kind: Literal['task', 'appointment', 'reminder']
    title: Title
    day: Day | None = None
    clock: Clock | None = None
    all_day: StrictBool = False
    reminder_requested: StrictBool = False

    @field_validator('title')
    @classmethod
    def nonblank(cls, v):
        return stored_text(v)


class Reverse(Strict):
    key: Key
