from fastapi import Request
from starlette.concurrency import run_in_threadpool
from sqlmodel import Session

from database import engine
from config import DEFAULT_THEME, validThemes
from models.userSettings import UserSettings
from dependencies import getCurrentUser


def resolveUser(request: Request):
    with Session(engine) as session:
        user = getCurrentUser(request, session)
        settings = session.get(UserSettings, user.id) if user is not None else None
        theme = settings.theme if settings is not None and settings.theme in validThemes else DEFAULT_THEME
        return user, theme


async def authMiddleware(request: Request, call_next):
    request.state.user = None
    request.state.theme = DEFAULT_THEME

    if not request.url.path.startswith("/static/"):
        request.state.user, request.state.theme = await run_in_threadpool(resolveUser, request)

    return await call_next(request)