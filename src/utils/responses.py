from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from config import folder, ACCESS_TOKEN_EXPIRE_MINUTES, SECURE_COOKIES
from services.auth import createAccessToken
from config import DEFAULT_THEME
from utils.dates import localTime
from utils.postFormatting import formatPost
from utils.csrf import getThemeCsrfToken
from urllib.parse import urlsplit

def userContext(request: Request):
    user = getattr(request.state, "user", None)
    return {"profilePicture": getattr(request.state, "profilePicture", None), "preferences": getattr(request.state, "preferences", None), "isAdmin": getattr(request.state, "isAdmin", False), "user": user, "theme": getattr(request.state, "theme", DEFAULT_THEME), "themeCsrfToken": getThemeCsrfToken(request) if user is not None else ""}


templates = Jinja2Templates(directory=str(folder / "templates"), context_processors=[userContext])
templates.env.filters["localTime"] = localTime
templates.env.filters["formatPost"] = formatPost


def createLoginResponse(userId: int):
    token = createAccessToken(userId)
    response = RedirectResponse(url="/", status_code=303)
    response.set_cookie(key="access_token", value=token, httponly=True, secure=SECURE_COOKIES, samesite="lax", max_age=ACCESS_TOKEN_EXPIRE_MINUTES*60)

    return response


def createLogoutResponse():
    response = RedirectResponse(url="/login", status_code=303)
    response.delete_cookie(key="access_token")

    return response


def signupError(request: Request, message: str, name: str = "", email: str = "", status_code: int = 400):
    return templates.TemplateResponse(request=request, name="signup.html", context={"error": message, "name_value": name, "email_value": email}, status_code=status_code)


def loginError(request: Request, message: str = "", email: str = "", status_code: int = 400):
    return templates.TemplateResponse(request=request, name="login.html", context={"error": message, "email_value": email}, status_code=status_code)


def redirectBack(request: Request):
    try:
        referer = urlsplit(request.headers.get("referer", ""))
        current = request.url

        if referer.scheme != current.scheme or referer.netloc != current.netloc:
            return RedirectResponse(url="/", status_code=303)

        path = referer.path or "/"

        if not path.startswith("/") or path.startswith("//") or "\\" in path:
            return RedirectResponse(url="/", status_code=303)

        if referer.query:
            path += "?" + referer.query

        return RedirectResponse(url=path, status_code=303)

    except ValueError:
        return RedirectResponse(url="/", status_code=303)