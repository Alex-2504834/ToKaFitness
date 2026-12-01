from fastapi import APIRouter, Request
from sqlmodel import select
from database import SessionDep
from models.content import Articles
from utils.responses import templates

router = APIRouter()


@router.get("/")
def home(request: Request, session: SessionDep):
    articles = session.exec(select(Articles).where(Articles.price_pence == 0).order_by(Articles.id.desc()).limit(3)).all()
    return templates.TemplateResponse(request=request, name="index.html", context={"title": "ToKa Fitness", "articles": articles})


@router.get("/explore")
def explore(request: Request, session: SessionDep):
    return search(request, session)


@router.get("/search")
def search(request: Request, session: SessionDep, query: str = "", category: str = ""):
    articles = session.exec(select(Articles)).all()
    articles = [article for article in articles if (not category or article.category == category) and query.lower() in (article.title + " " + article.summary).lower()]
    return templates.TemplateResponse(request=request, name="fitness.html", context={"title": "Search results", "articles": articles, "query": query, "category": category, "access": ""})
