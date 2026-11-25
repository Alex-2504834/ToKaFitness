from fastapi import Request
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates

from config import folder, ACCESS_TOKEN_EXPIRE_MINUTES, SECURE_COOKIES
from services.auth import createAccessToken

templates = Jinja2Templates(directory=str(folder / "templates"))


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
