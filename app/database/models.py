from datetime import UTC, datetime
from uuid import UUID, uuid4

from sqlmodel import Field, SQLModel


class Audio(SQLModel, table=True):
    __tablename__ = "audio" # by default, SQLModel uses the class name as the table name, but you can override it by specifying the __tablename__ attribute. In this case, the table name is explicitly set to "audio".

    id: UUID = Field(default_factory=uuid4, primary_key=True, index=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))

    filepath: str
    censored_filepath: str