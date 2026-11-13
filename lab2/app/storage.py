import os
from pathlib import Path
from tempfile import NamedTemporaryFile
from threading import Lock

from pydantic import BaseModel, Field

from .schemas import NoteInput, NoteRead


class NoteFile(BaseModel):
    next_id: int = Field(default=1, gt=0)
    notes: list[NoteRead] = Field(default_factory=list)


class JsonNoteStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.lock = Lock()

    def _load(self) -> NoteFile:
        try:
            return NoteFile.model_validate_json(self.path.read_bytes())
        except FileNotFoundError:
            return NoteFile()

    def _save(self, data: NoteFile) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        contents = data.model_dump_json(indent=2) + "\n"
        with NamedTemporaryFile(dir=self.path.parent, delete=False) as temporary:
            temporary_path = Path(temporary.name)
        try:
            temporary_path.write_text(contents, encoding="utf-8")
            temporary_path.replace(self.path)
        finally:
            temporary_path.unlink(missing_ok=True)

    def list(self) -> list[NoteRead]:
        with self.lock:
            return self._load().notes

    def get(self, note_id: int) -> NoteRead | None:
        with self.lock:
            notes = self._load().notes
            return next((note for note in notes if note.id == note_id), None)

    def create(self, note: NoteInput) -> NoteRead:
        with self.lock:
            data = self._load()
            created = NoteRead(id=data.next_id, **note.model_dump())
            data.notes.append(created)
            data.next_id += 1
            self._save(data)
            return created

    def delete(self, note_id: int) -> bool:
        with self.lock:
            data = self._load()
            remaining = [note for note in data.notes if note.id != note_id]
            if len(remaining) == len(data.notes):
                return False
            data.notes = remaining
            self._save(data)
            return True


default_dir = Path(__file__).resolve().parents[1] / "data"
data_dir = Path(os.environ.get("NOTES_DATA_DIR", default_dir))
store = JsonNoteStore(data_dir / "notes.json")
