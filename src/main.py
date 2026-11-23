from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

folder = Path(__file__).resolve().parent

app = FastAPI()
app.mount("/static", StaticFiles(directory=str(folder / "static")), name="static")
templates = Jinja2Templates(directory=str(folder / "templates"))

@app.get("/", response_class=HTMLResponse)
def root(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})

@app.get("/explore", response_class=HTMLResponse)
def explore(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})

@app.get("/sign-up", response_class=HTMLResponse)
def signup(request: Request):
    return templates.TemplateResponse(request=request, name="signup.html", context={"project_name": "TokaFitness"})

@app.get("/login", response_class=HTMLResponse)
def login(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})


@app.get("/home", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})


@app.get("/book", response_class=HTMLResponse)
def book(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})

@app.get("/advice", response_class=HTMLResponse)
def advice(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})

@app.get("/posts", response_class=HTMLResponse)
def posts(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})

@app.get("/routine", response_class=HTMLResponse)
def routine(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"project_name": "TokaFitness"})
