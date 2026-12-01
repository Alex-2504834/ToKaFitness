from sqlmodel import Field, SQLModel


class Admins(SQLModel, table=True):
    user_id: int = Field(primary_key=True, foreign_key="users.id")
