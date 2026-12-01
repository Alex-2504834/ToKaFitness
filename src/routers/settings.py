from fastapi import APIRouter, Form, HTTPException, Request
from fastapi.responses import RedirectResponse
from config import validThemes
from database import SessionDep
from models.preferences import AccessibilitySettings
from models.users import Users
from services.auth import hashPassword, verifyPassword
from utils.validation import validatePassword
from utils.guards import checkCsrf, cleanText
from utils.csrf import verifyThemeCsrfToken
from utils.responses import templates, redirectBack, createLogoutResponse
from services.accountDeletion import deleteUserAccount

from dependencies import RequiredUserDep
from services.userSettings import updateUserTheme

router = APIRouter()

@router.get("/settings")
def settings(request: Request, user: RequiredUserDep):
    return templates.TemplateResponse(request=request, name="settings.html", context={"title": "Account Settings"})


@router.post("/settings/theme")
def changeTheme(request: Request, user: RequiredUserDep, theme: str = Form(...), csrfToken: str = Form(...)):
    if not verifyThemeCsrfToken(request, csrfToken):
        raise HTTPException(status_code=403, detail="Invalid CSRF token")

    if theme not in validThemes:
        raise HTTPException(status_code=400, detail="Invalid theme")

    updateUserTheme(user.id, theme)

    return redirectBack(request)

@router.post("/settings/accessibility")
def changeAccessibility(request: Request, session: SessionDep, user: RequiredUserDep, textSize: str = Form(...), highContrast: bool = Form(False), reducedMotion: bool = Form(False), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    if textSize not in ("normal", "large", "extra"):
        raise HTTPException(status_code=400)
    item = session.get(AccessibilitySettings, user.id) or AccessibilitySettings(user_id=user.id)
    item.text_size, item.high_contrast, item.reduced_motion = textSize, highContrast, reducedMotion
    session.add(item)
    session.commit()
    return RedirectResponse(url="/settings", status_code=303)


@router.post("/settings/name")
def changeName(request: Request, session: SessionDep, user: RequiredUserDep, name: str = Form(...), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    item = session.get(Users, user.id)
    item.name = cleanText(name, 100)
    session.add(item)
    session.commit()
    return RedirectResponse(url="/settings", status_code=303)


@router.post("/settings/password")
def changePassword(request: Request, session: SessionDep, user: RequiredUserDep, currentPassword: str = Form(...), password: str = Form(...), confirm_password: str = Form(...), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    item = session.get(Users, user.id)
    error = validatePassword(password, confirm_password)
    if not verifyPassword(currentPassword, item.password_hash):
        error = "Incorrect current password"
    if error:
        return templates.TemplateResponse(request=request, name="settings.html", context={"title": "Account Settings", "error": error}, status_code=400)
    item.password_hash = hashPassword(password)
    session.add(item)
    session.commit()
    return RedirectResponse(url="/settings", status_code=303)


@router.get("/settings/delete")
def deleteAccountPage(request: Request, user: RequiredUserDep):
    return templates.TemplateResponse(request=request, name="deleteAccount.html", context={"title": "Delete account"})


@router.post("/settings/delete")
def deleteAccount(request: Request, session: SessionDep, user: RequiredUserDep, password: str = Form(...), confirm: bool = Form(False), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    if not confirm or not deleteUserAccount(session, user.id, password):
        return templates.TemplateResponse(request=request, name="deleteAccount.html", context={"title": "Delete account", "error": "Confirm deletion and enter your current password"}, status_code=400)
    response = createLogoutResponse()
    response.headers["location"] = "/"
    return response
