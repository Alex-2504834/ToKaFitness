from fastapi import APIRouter, Request, Form
from fastapi.responses import RedirectResponse

from services.auth import hashPassword
from services.users import DatabaseUserHit, lookForUser, getUserByEmail, createUserAccount
from utils.validation import validatePassword
from utils.responses import templates, loginError, signupError, createLoginResponse, createLogoutResponse
from dependencies import CurrentUserDep, RequiredUserDep
from utils.guards import checkCsrf

router = APIRouter()


@router.get("/login")
def login(request: Request, user: CurrentUserDep):
    if user is not None:
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(request=request, name="login.html", context={"title": "Login"})

@router.get("/signup")
def signup(request: Request, user: CurrentUserDep):
    if user is not None:
        return RedirectResponse(url="/", status_code=303)

    return templates.TemplateResponse(request=request, name="signup.html", context={"title": "Sign-up"})


@router.post("/signup")
def createAccount(request: Request, name: str = Form(...), email: str = Form(...), password: str = Form(...), confirm_password: str = Form(...)):
    email = email.strip().lower()
    error = validatePassword(password, confirm_password)
    if error:
        return signupError(request=request, message=error, name=name, email=email, status_code=400)

    if getUserByEmail(email) is not None:
        return signupError(request=request, message="Email is already in use", name=name, email=email, status_code=400)

    if not createUserAccount(name=name, email=email, passwordHash=hashPassword(password)):
        return signupError(request=request, message="Could not create account", name=name, email=email, status_code=400)

    user = getUserByEmail(email)

    if user is None:
        return RedirectResponse(url="/login", status_code=303)

    return createLoginResponse(user.id)

@router.post("/login")
def loginUserIn(request: Request, email: str = Form(...), password: str = Form(...)):
    email = email.strip().lower()
    result = lookForUser(email, password)

    if not (result == DatabaseUserHit.FULLHIT):
        return loginError(request=request, message="Incorrect email or password", email=email, status_code=400)


    user = getUserByEmail(email)

    if user is None:
        return loginError(request=request, message="Incorrect email or password", email=email, status_code=400)

    return createLoginResponse(user.id)


@router.post("/logout")
def logoutUser(request: Request, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    return createLogoutResponse()


@router.get("/test-auth")
def testAuth(user: CurrentUserDep):
    if user is None:
        return {"loggedIn": False}

    return {"loggedIn": True, "userId": user.id, "name": user.name}
