from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from config import validThemes
from utils.csrf import verifyThemeCsrfToken
from utils.responses import templates, redirectBack

from dependencies import RequiredUserDep
from services.userSettings import updateUserTheme

router = APIRouter()

@router.get("/settings")
def settings(request: Request, user: RequiredUserDep):
    return templates.TemplateResponse(request=request, name="settings.html", context={"title": "Account Settings"})


@router.post("/settings/theme")
def changeTheme(request: Request, user: RequiredUserDep, theme: str = Form(...), csrfToken: str = Form(...), returnPage: str = Form("home")):
    if not verifyThemeCsrfToken(request, csrfToken):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")

    if theme not in validThemes:
        raise HTTPException(status_code=400, detail="Invalid theme")

    updateUserTheme(user.id, theme)

    return redirectBack(request)