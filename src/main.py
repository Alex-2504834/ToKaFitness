from pathlib import Path
from contextlib import asynccontextmanager
import re
from pwdlib import PasswordHash

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Form
from fastapi.responses import RedirectResponse
from fastapi import APIRouter
from fastapi import Depends
from enum import Enum, auto

from typing import Annotated

from fastapi import Depends, FastAPI, HTTPException, Query
from sqlmodel import Field, Session, SQLModel, create_engine, select

from database import Users

import jwt
import os
from dotenv import load_dotenv

from datetime import datetime, timedelta, timezone
from jwt.exceptions import InvalidTokenError

folder = Path(__file__).resolve().parent

load_dotenv(folder / ".env")

SECRET_KEY = os.environ["JWT_SECRET_KEY"]
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60

sqliteFileName = str(folder / "database.db")
sqliteUrl = f"sqlite:///{sqliteFileName}"

connectArgs = {"check_same_thread": False}
engine = create_engine(sqliteUrl, connect_args=connectArgs)

passwordHasher = PasswordHash.recommended()

class DatabaseUserHit(Enum):
    FULLHIT = auto()
    PARTHIT = auto()
    MISS = auto()


def createDatabaseAndTables():
    SQLModel.metadata.create_all(engine)


def getDatabaseSession():
    with Session(engine) as session:
        yield session

SessionDep = Annotated[Session, Depends(getDatabaseSession)]

@asynccontextmanager
async def lifespan(app: FastAPI):
    createDatabaseAndTables()
    yield

app = FastAPI(lifespan=lifespan)
app.mount("/static", StaticFiles(directory=str(folder / "static")), name="static")
templates = Jinja2Templates(directory=str(folder / "templates"))


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "ToKa Fitness"})

@app.get("/book")
async def book(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Book"})

@app.get("/advice")
async def advice(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Advice"})

@app.get("/posts")
async def posts(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Posts"})


@app.get("/routine")
async def routine(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Routine"})

@app.get("/explore")
async def explore(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Explore"})

@app.get("/login")
async def login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html", context={"title": "Login"})

@app.get("/signup")
async def signup(request: Request):
    return templates.TemplateResponse(request=request, name="signup.html", context={"title": "Sign-up"})

@app.get("/search")
async def search(request: Request, query: str = "", category: str = ""):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": f"Search: {query}"})



@app.post("/signup")
async def createAccount(request: Request, name: str = Form(...), email: str = Form(...), password: str = Form(...), confirm_password: str = Form(...)):
    if password != confirm_password:
        return signupError(request=request, message="Passwords do not match", name=name, email=email,  status_code=400)

    if len(password) < 12:
        return signupError(request=request, message="Password must be at least 12 characters", name=name, email=email,  status_code=400)

    if not any(character.isupper() for character in password):
        return signupError(request=request, message="Password must be at least 1 upper character", name=name, email=email,  status_code=400)
        

    if not any(character.islower() for character in password):
        return signupError(request=request, message="Password must be at least 1 lower character", name=name, email=email,  status_code=400)

    if not any(character.isdigit() for character in password):
        return signupError(request=request, message="Password must be at least 1 number", name=name, email=email,  status_code=400)

    if re.search("[!-\\/:-@[-`{-~]", password) == None:
        return signupError(request=request, message="Password must be at least 1 special character", name=name, email=email,  status_code=400)

    if lookForUser(email, password) == DatabaseUserHit.MISS:
        if createUserAccount(name=name, email=email, passwordHash=hashPassword(password)):
            return RedirectResponse(url="/login", status_code=303)
        else: 
            return signupError(request=request, message="Could not create account", name=name, email=email,  status_code=400)
    else: 
        return signupError(request=request, message="Email is already in use", name=name, email=email,  status_code=400)



@app.post("/login")
async def loginUserIn(request: Request, email: str = Form(...), password: str = Form(...)):
    result = lookForUser(email, password)

    if result == DatabaseUserHit.MISS:
        return loginError(request=request, message="Could not find account", email=email, status_code=400)
    
    if result == DatabaseUserHit.PARTHIT:
        return loginError(request=request, message="Incorrect email or password", email=email, status_code=400)

    user = getUserByEmail(email)

    return createLoginResponse(user.id)


@app.post("/logout")
async def logoutUser():
    return createLogoutResponse()


def createAccessToken(userId: int):
    expiry = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    payload = {"sub": str(userId), "exp": expiry}

    return jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM)

def decodeAccessToken(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM], options={"require": ["sub", "exp"]})
        return int(payload["sub"])

    except (InvalidTokenError, ValueError):
        return None


def createLoginResponse(userId: int):
    token = createAccessToken(userId)

    reponse = RedirectResponse(url="/", status_code=303)

    reponse.set_cookie(key="access_token", value=token, httponly=True, secure=False, samesite="lax", max_age=ACCESS_TOKEN_EXPIRE_MINUTES*60)

    return reponse


def createLogoutResponse():
    reponse = RedirectResponse(url="/login", status_code=303)

    reponse.delete_cookie(key="access_token")
    return reponse

def getUserByEmail(email: str):
    with Session(engine) as session:
        statement = select(Users).where(Users.email == email)
        return session.exec(statement).first()


def signupError(request: Request, message: str, name: str = "", email: str = "", status_code: int = 400):
    return templates.TemplateResponse(request=request, name="signup.html", context={"error": message, "name_value": name, "email_value": email}, status_code=status_code)

def loginError(request: Request, message: str = "", email: str = "", status_code: int = 400):
    return templates.TemplateResponse(request=request, name="login.html", context={"error": message, "email_value": email}, status_code=status_code)

def getCurrentUser(request: Request, session: SessionDep):
    token = request.cookies.get("access_token")

    if not token:
        return None

    userId = decodeAccessToken(token)

    if userId is None:
        return None

    return session.get(Users, userId)

CurrentUserDep = Annotated[Users | None, Depends(getCurrentUser)]

def hashPassword(password: str):
    return passwordHasher.hash(password)

def verifyPassword(plainPassword, hashedPassword):
    return passwordHasher.verify(plainPassword, hashedPassword)

def lookForUser(email: str, password: str):
    try:
        with Session(engine) as session:
            statement = select(Users).where(Users.email == email)
            results = session.exec(statement)
            if results:
                for user in results:
                    if verifyPassword(password, user.password_hash):
                        return DatabaseUserHit.FULLHIT
                    else:
                        return DatabaseUserHit.PARTHIT
    except Exception as error:
        print(error)
    return DatabaseUserHit.MISS

def createUserAccount(name, email, passwordHash):
    try:
        user = Users(name=name, email=email, password_hash=passwordHash)
        with Session(engine) as session:
            session.add(user)
            session.commit()
            session.refresh(user)
            return True
    except Exception as error:
        print(error)
        return False



    
@app.get("/test-auth")
async def testAuth(user: CurrentUserDep):
    if user is None:
        return {"loggedIn": False}

    return {
        "loggedIn": True,
        "userId": user.id,
        "name": user.name
    }