from typing import Annotated
from fastapi import Request, Depends

from database import SessionDep
from models.users import Users
from services.auth import decodeAccessToken
from fastapi import HTTPException


def getCurrentUser(request: Request, session: SessionDep):
    token = request.cookies.get("access_token")

    if not token:
        return None

    userId = decodeAccessToken(token)

    if userId is None:
        return None

    return session.get(Users, userId)


def getAuthenticatedUser(request: Request):
    return getattr(request.state, "user", None)


def requireUser(request: Request):
    user = getAuthenticatedUser(request)

    if user is None:
        raise HTTPException(status_code=303, headers={"Location": "/login"})

    return user


RequiredUserDep = Annotated[Users, Depends(requireUser)]

CurrentUserDep = Annotated[Users | None, Depends(getAuthenticatedUser)]