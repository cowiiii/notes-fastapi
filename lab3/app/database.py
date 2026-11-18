import os
from collections.abc import Iterator
from pathlib import Path

from sqlalchemy import Text, create_engine
from sqlalchemy.engine import URL
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker


default_dir = Path(__file__).resolve().parents[1] / "data"
data_dir = Path(os.environ.get("NOTES_DATA_DIR", default_dir))
db_url = URL.create("sqlite", database=str(data_dir / "notes.db"))
engine = create_engine(db_url)
SessionLocal = sessionmaker(engine, expire_on_commit=False)


class Base(DeclarativeBase):
    pass


class Note(Base):
    __tablename__ = "notes"
    __table_args__ = {"sqlite_autoincrement": True}

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(Text)
    text: Mapped[str] = mapped_column(Text)


def get_session() -> Iterator[Session]:
    with SessionLocal() as session:
        yield session
