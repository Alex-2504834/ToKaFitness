import hmac
from fastapi import Request
from config import SECRET_KEY


def getThemeCsrfToken(request: Request):
    token = request.cookies.get("access_token", "")
    return hmac.digest(SECRET_KEY.encode(), ("theme-csrf:" + token).encode(), "sha256").hex() if token else ""


def verifyThemeCsrfToken(request: Request, csrfToken: str):
    expected = getThemeCsrfToken(request)
    return bool(expected) and hmac.compare_digest(expected.encode(), csrfToken.encode())
