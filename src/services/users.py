from enum import Enum, auto
from sqlmodel import Session, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import func, text

from database import engine
from models.users import Users, RetiredUserIds
from services.auth import verifyPassword


class DatabaseUserHit(Enum):
    FULLHIT = auto()
    PARTHIT = auto()
    MISS = auto()


def getUserByEmail(email: str):
    with Session(engine) as session:
        statement = select(Users).where(func.lower(Users.email) == email.lower())
        return session.exec(statement).first()


def lookForUser(email: str, password: str):
    user = getUserByEmail(email)
    if user is None:
        return DatabaseUserHit.MISS

    if verifyPassword(password, user.password_hash):
        return DatabaseUserHit.FULLHIT

    return DatabaseUserHit.PARTHIT


def createUserAccount(name, email, passwordHash):
    try:
        with Session(engine) as session:
            session.exec(text("BEGIN IMMEDIATE"))
            if session.exec(select(Users).where(func.lower(Users.email) == email.lower())).first() is not None:
                return False
            lastUser = session.exec(select(func.max(Users.id))).one() or 0
            lastRetired = session.exec(select(func.max(RetiredUserIds.user_id))).one() or 0
            user = Users(id=max(lastUser, lastRetired) + 1, name=name, email=email, password_hash=passwordHash)
            session.add(user)
            session.commit()
            session.refresh(user)
            return True
    except SQLAlchemyError as error:
        print(error)
        return False
