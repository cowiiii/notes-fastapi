from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, StringConstraints


NonEmptyText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1)]


class NoteInput(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={
            "example": {
                "title": "План на день",
                "text": "Купить продукты и распечатать отчёт.",
            }
        },
    )

    title: NonEmptyText
    text: NonEmptyText


class NoteRead(NoteInput):
    model_config = ConfigDict(from_attributes=True, json_schema_extra={})

    id: int = Field(gt=0)
