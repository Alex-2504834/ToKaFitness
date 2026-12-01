from fastapi import Request
from starlette.concurrency import run_in_threadpool
from sqlmodel import Session

from database import engine
from config import DEFAULT_THEME, validThemes
from models.userSettings import UserSettings
from models.preferences import AccessibilitySettings
from models.admins import Admins
from models.membership import ProfilePictures
from dependencies import getCurrentUser


def resolveUser(request: Request):
    with Session(engine) as session:
        user = getCurrentUser(request, session)
        settings = session.get(UserSettings, user.id) if user is not None else None
        theme = settings.theme if settings is not None and settings.theme in validThemes else DEFAULT_THEME
        preferences = session.get(AccessibilitySettings, user.id) if user is not None else None
        isAdmin = user is not None and session.get(Admins, user.id) is not None
        picture = session.get(ProfilePictures, user.id) if user is not None else None
        return user, theme, preferences, isAdmin, picture.image if picture else None


async def authMiddleware(request: Request, call_next):
    request.state.user = None
    request.state.theme = DEFAULT_THEME
    request.state.preferences = None
    request.state.isAdmin = False
    request.state.profilePicture = None

    if not request.url.path.startswith("/static/"):
        request.state.user, request.state.theme, request.state.preferences, request.state.isAdmin, request.state.profilePicture = await run_in_threadpool(resolveUser, request)

    return await call_next(request)