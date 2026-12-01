from typing import Annotated
from fastapi import Depends
from sqlmodel import Session, SQLModel, create_engine

from config import sqliteUrl
from models.users import Users, RetiredUserIds
from models.admins import Admins
from models.membership import Subscriptions, ProfilePictures
from models.userSettings import UserSettings

from models.content import Articles, ArticlePurchases, SavedArticles
from models.bookings import TrainingSessions, Bookings
from models.plans import Plans, PlanItems
from models.social import Posts, Comments, Likes, PostImages, InlinePostImages
from models.preferences import AccessibilitySettings
from sqlalchemy import event

connectArgs = {"check_same_thread": False}
engine = create_engine(sqliteUrl, connect_args=connectArgs)


@event.listens_for(engine, "connect")
def enableForeignKeys(connection, record):
    connection.execute("PRAGMA foreign_keys=ON")


def createDatabaseAndTables():
    SQLModel.metadata.create_all(engine)


def getDatabaseSession():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(getDatabaseSession)]
