from datetime import datetime
from sqlmodel import Field, SQLModel


class Subscriptions(SQLModel, table=True):
    user_id: int = Field(primary_key=True, foreign_key="users.id")
    expires_at: datetime
    auto_renew: bool = True


class ProfilePictures(SQLModel, table=True):
    user_id: int = Field(primary_key=True, foreign_key="users.id")
    image: str
