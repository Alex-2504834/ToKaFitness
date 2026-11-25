from enum import Enum, auto
from sqlmodel import Session, select
from sqlalchemy.exc import SQLAlchemyError

from database import engine
from models.users import Users
from services.auth import verifyPassword


class DatabaseUserHit(Enum):
    FULLHIT = auto()
    PARTHIT = auto()
    MISS = auto()


def getUserByEmail(email: str):
    with Session(engine) as session:
        statement = select(Users).where(Users.email == email)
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
        user = Users(name=name, email=email, password_hash=passwordHash)
        with Session(engine) as session:
            session.add(user)
            session.commit()
            session.refresh(user)
            return True
    except SQLAlchemyError as error:
        print(error)
        return False
