from sqlmodel import Session

from database import engine
from config import DEFAULT_THEME, validThemes
from models.userSettings import UserSettings


def getUserSettings(userId: int):
    with Session(engine) as session:
        return session.get(UserSettings, userId)


def getUserTheme(userId: int):
    settings = getUserSettings(userId)

    if settings is None or settings.theme not in validThemes:
        return DEFAULT_THEME

    return settings.theme


def updateUserTheme(userId: int, theme: str):
    with Session(engine) as session:
        settings = session.get(UserSettings, userId)

        if settings is None:
            settings = UserSettings(user_id=userId, theme=theme)
        else:
            settings.theme = theme

        session.add(settings)
        session.commit()