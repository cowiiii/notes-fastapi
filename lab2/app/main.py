from typing import Annotated

from fastapi import FastAPI, HTTPException, Path, Response, status

from .schemas import NoteInput, NoteRead
from .storage import store


app = FastAPI(title="Блокнот", version="2.0")
NoteId = Annotated[int, Path(ge=1, le=9_223_372_036_854_775_807)]
not_found = {404: {"description": "Заметка не найдена"}}


@app.get("/", summary="Список заметок")
def list_notes() -> list[NoteRead]:
    return store.list()


@app.get("/{note_id}", summary="Открыть заметку", responses=not_found)
def get_note(note_id: NoteId) -> NoteRead:
    note = store.get(note_id)
    if note is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    return note


@app.post("/", status_code=status.HTTP_201_CREATED, summary="Создать заметку")
def create_note(note: NoteInput) -> NoteRead:
    return store.create(note)


@app.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить заметку",
    responses=not_found,
)
def delete_note(note_id: NoteId) -> Response:
    if not store.delete(note_id):
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    return Response(status_code=status.HTTP_204_NO_CONTENT)
