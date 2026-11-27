import os
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Request, Response, status
from pymongo import MongoClient

from .database import MongoNoteStore
from .schemas import NoteInput, NoteRead


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    url = os.environ.get("MONGO_URL", "mongodb://localhost:27017")
    database = os.environ.get("MONGO_DATABASE", "notes")
    with MongoClient(url, serverSelectionTimeoutMS=5000) as client:
        client.admin.command("ping")
        app.state.store = MongoNoteStore(client[database])
        yield


def get_store(request: Request) -> MongoNoteStore:
    return request.app.state.store


app = FastAPI(title="Блокнот", version="4.0", lifespan=lifespan)
NoteId = Annotated[int, Path(ge=1, le=9_223_372_036_854_775_807)]
NoteStore = Annotated[MongoNoteStore, Depends(get_store)]
not_found = {404: {"description": "Заметка не найдена"}}


@app.get("/", summary="Список заметок")
def list_notes(store: NoteStore) -> list[NoteRead]:
    return store.list()


@app.get("/{note_id}", summary="Открыть заметку", responses=not_found)
def get_note(note_id: NoteId, store: NoteStore) -> NoteRead:
    note = store.get(note_id)
    if note is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    return note


@app.post("/", status_code=status.HTTP_201_CREATED, summary="Создать заметку")
def create_note(note: NoteInput, store: NoteStore) -> NoteRead:
    return store.create(note)


@app.put("/{note_id}", summary="Обновить заметку", responses=not_found)
def update_note(note_id: NoteId, note: NoteInput, store: NoteStore) -> NoteRead:
    updated = store.update(note_id, note)
    if updated is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    return updated


@app.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить заметку",
    responses=not_found,
)
def delete_note(note_id: NoteId, store: NoteStore) -> Response:
    if not store.delete(note_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
