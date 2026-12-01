from sqlmodel import Field, SQLModel


class Users(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    email: str
    password_hash: str


class RetiredUserIds(SQLModel, table=True):
    user_id: int = Field(primary_key=True)
