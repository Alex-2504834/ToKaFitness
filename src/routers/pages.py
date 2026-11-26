from fastapi import APIRouter, Request

from utils.responses import templates

router = APIRouter()


@router.get("/")
def home(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "ToKa Fitness"})


@router.get("/book")
def book(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Book"})


@router.get("/fitness")
def fitness(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Health and Fitness"})


@router.get("/posts")
def posts(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Posts"})


@router.get("/routine")
def routine(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Routine"})


@router.get("/explore")
def explore(request: Request):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "Explore"})


@router.get("/search")
def search(request: Request, query: str = "", category: str = ""):
    return templates.TemplateResponse(request=request, name="index.html", context={"title": f"Search: {query}"})

