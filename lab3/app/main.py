from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Path, Response, status
from sqlalchemy import delete, select, update
from sqlalchemy.orm import Session

from .database import Base, Note, data_dir, engine, get_session
from .schemas import NoteInput, NoteRead


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    data_dir.mkdir(parents=True, exist_ok=True)
    Base.metadata.create_all(engine)
    try:
        yield
    finally:
        engine.dispose()


app = FastAPI(title="Блокнот", version="3.0", lifespan=lifespan)
NoteId = Annotated[int, Path(ge=1, le=9_223_372_036_854_775_807)]
NoteSession = Annotated[Session, Depends(get_session)]
not_found = {404: {"description": "Заметка не найдена"}}


@app.get("/", response_model=list[NoteRead], summary="Список заметок")
def list_notes(session: NoteSession) -> list[Note]:
    return list(session.scalars(select(Note).order_by(Note.id)))


@app.get("/{note_id}", response_model=NoteRead, summary="Открыть заметку", responses=not_found)
def get_note(note_id: NoteId, session: NoteSession) -> Note:
    note = session.get(Note, note_id)
    if note is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    return note


@app.post(
    "/",
    response_model=NoteRead,
    status_code=status.HTTP_201_CREATED,
    summary="Создать заметку",
)
def create_note(note: NoteInput, session: NoteSession) -> Note:
    created = Note(**note.model_dump())
    session.add(created)
    session.commit()
    return created


@app.put(
    "/{note_id}",
    response_model=NoteRead,
    summary="Обновить заметку",
    responses=not_found,
)
def update_note(note_id: NoteId, note: NoteInput, session: NoteSession) -> Note:
    statement = (
        update(Note).where(Note.id == note_id).values(**note.model_dump()).returning(Note)
    )
    updated = session.scalars(statement).one_or_none()
    if updated is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    session.commit()
    return updated


@app.delete(
    "/{note_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Удалить заметку",
    responses=not_found,
)
def delete_note(note_id: NoteId, session: NoteSession) -> Response:
    statement = delete(Note).where(Note.id == note_id).returning(Note.id)
    if session.scalar(statement) is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Заметка не найдена")
    session.commit()
    return Response(status_code=status.HTTP_204_NO_CONTENT)
