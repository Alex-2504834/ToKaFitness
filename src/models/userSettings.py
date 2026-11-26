from sqlmodel import Field, SQLModel


class UserSettings(SQLModel, table=True):
    user_id: int = Field(primary_key=True, foreign_key="users.id")
    theme: str = Field(default="olive")