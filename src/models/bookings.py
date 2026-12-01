from datetime import datetime
from sqlmodel import Field, SQLModel
from sqlalchemy import UniqueConstraint


class TrainingSessions(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    name: str
    start_time: datetime
    duration: int = 60
    capacity: int = 1
    price_pence: int = 3000


class Bookings(SQLModel, table=True):
    __table_args__ = (UniqueConstraint("user_id", "session_id"),)
    id: int | None = Field(default=None, primary_key=True)
    user_id: int = Field(foreign_key="users.id")
    session_id: int = Field(foreign_key="trainingsessions.id")
