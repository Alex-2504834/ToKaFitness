from datetime import datetime, timezone
from sqlmodel import Field, SQLModel
from sqlalchemy import UniqueConstraint


class Articles(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    title: str
    category: str
    summary: str
    body: str
    image: str = ""
    price_pence: int = 0


class ArticlePurchases(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("user_id", "article_id"),)
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    article_id: int = Field(foreign_key="articles.id")


class SavedArticles(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("user_id", "article_id"),)
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    article_id: int = Field(foreign_key="articles.id")
