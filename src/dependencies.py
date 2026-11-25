from typing import Annotated
from fastapi import Request, Depends

from database import SessionDep
from models.users import Users
from services.auth import decodeAccessToken


def getCurrentUser(request: Request, session: SessionDep):
    token = request.cookies.get("access_token")

    if not token:
        return None

    userId = decodeAccessToken(token)

    if userId is None:
        return None

    return session.get(Users, userId)

CurrentUserDep = Annotated[Users | None, Depends(getCurrentUser)]
