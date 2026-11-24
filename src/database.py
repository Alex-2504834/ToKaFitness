from typing import Annotated
from pathlib import Path

from sqlmodel import Field, Session, SQLModel, create_engine, select

class Users(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    email: str
    password_hash: str