from datetime import datetime, timezone
from sqlmodel import Field, SQLModel
from sqlalchemy import UniqueConstraint


class Posts(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    body: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class Comments(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    post_id: int = Field(foreign_key="posts.id")
    user_id: int = Field(foreign_key="users.id")
    body: str


class Likes(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("user_id", "post_id"),)
    id: int | None = Field(default=None, primary_key=True)
    post_id: int = Field(foreign_key="posts.id")
    user_id: int = Field(foreign_key="users.id")


class PostImages(SQLModel, table=True):
    post_id: int = Field(primary_key=True, foreign_key="posts.id")
    image: bytes
    alt: str = ""


class InlinePostImages(SQLModel, table=True):
    post_id: int = Field(primary_key=True, foreign_key="posts.id")
    position: int = Field(primary_key=True)
    image: bytes
    alt: str = ""
