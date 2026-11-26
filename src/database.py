from typing import Annotated
from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

from config import sqliteUrl
from models.users import Users
from models.userSettings import UserSettings

connectArgs = {"check_same_thread": False}
engine = create_engine(sqliteUrl, connect_args=connectArgs)


def createDatabaseAndTables():
    SQLModel.metadata.create_all(engine)


def getDatabaseSession():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(getDatabaseSession)]
