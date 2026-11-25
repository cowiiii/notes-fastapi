from typing import Any

from pymongo import ReturnDocument
from pymongo.database import Database

from .schemas import NoteInput, NoteRead


def read_note(document: dict[str, Any]) -> NoteRead:
    return NoteRead(id=document["_id"], title=document["title"], text=document["text"])


class MongoNoteStore:
    def __init__(self, database: Database[dict[str, Any]]) -> None:
        self.notes = database["notes"]
        self.counters = database["counters"]

    def list(self) -> list[NoteRead]:
        return [read_note(document) for document in self.notes.find().sort("_id", 1)]

    def get(self, note_id: int) -> NoteRead | None:
        document = self.notes.find_one({"_id": note_id})
        return read_note(document) if document is not None else None

    def create(self, note: NoteInput) -> NoteRead:
        counter = self.counters.find_one_and_update(
            {"_id": "notes"},
            {"$inc": {"value": 1}},
            upsert=True,
            return_document=ReturnDocument.AFTER,
        )
        if counter is None:
            raise RuntimeError("MongoDB did not return the note counter")
        document = {"_id": counter["value"], **note.model_dump()}
        self.notes.insert_one(document)
        return read_note(document)

    def update(self, note_id: int, note: NoteInput) -> NoteRead | None:
        document = self.notes.find_one_and_replace(
            {"_id": note_id},
            {"_id": note_id, **note.model_dump()},
            return_document=ReturnDocument.AFTER,
        )
        return read_note(document) if document is not None else None

    def delete(self, note_id: int) -> bool:
        return self.notes.delete_one({"_id": note_id}).deleted_count == 1
