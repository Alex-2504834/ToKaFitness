from fastapi import HTTPException, Request
from models.admins import Admins
from utils.csrf import verifyThemeCsrfToken


def checkCsrf(request: Request, csrfToken: str):
    if not verifyThemeCsrfToken(request, csrfToken):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")


def checkAdmin(user, session):
    if user is None or session.get(Admins, user.id) is None:
        raise HTTPException(status_code=403, detail="Administrator access required")


def cleanText(value: str, limit: int):
    value = value.strip()
    if not value or len(value) > limit:
        raise HTTPException(status_code=400, detail="Invalid text length")
    return value
