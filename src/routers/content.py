from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import select
from sqlalchemy.exc import IntegrityError
from database import SessionDep
from dependencies import CurrentUserDep, RequiredUserDep
from models.content import Articles, ArticlePurchases, SavedArticles
from utils.responses import templates
from utils.guards import checkCsrf
from services.membership import activeSubscription

router = APIRouter()


@router.get("/fitness")
def fitness(request: Request, session: SessionDep, category: str = "", access: str = "", query: str = ""):
    articles = session.exec(select(Articles).order_by(Articles.id.desc())).all()
    articles = [article for article in articles if (not category or article.category == category) and (not query or query.lower() in (article.title + " " + article.summary).lower()) and (access != "free" or article.price_pence == 0) and (access != "paid" or article.price_pence > 0)]
    return templates.TemplateResponse(request=request, name="fitness.html", context={"title": "Health and Fitness", "articles": articles, "category": category, "access": access, "query": query})


@router.get("/fitness/{articleId}")
def article(request: Request, articleId: int, session: SessionDep, user: CurrentUserDep):
    item = session.get(Articles, articleId)
    if item is None:
        raise HTTPException(status_code=404)
    purchased = user is not None and session.exec(select(ArticlePurchases).where(ArticlePurchases.user_id == user.id, ArticlePurchases.article_id == articleId)).first() is not None
    saved = user is not None and session.exec(select(SavedArticles).where(SavedArticles.user_id == user.id, SavedArticles.article_id == articleId)).first() is not None
    return templates.TemplateResponse(request=request, name="article.html", context={"title": item.title, "article": item, "unlocked": item.price_pence == 0 or purchased or (user is not None and activeSubscription(session, user.id) is not None), "saved": saved})


@router.post("/fitness/{articleId}/save")
def saveArticle(request: Request, articleId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    if session.get(Articles, articleId) is None:
        raise HTTPException(status_code=404)
    saved = session.exec(select(SavedArticles).where(SavedArticles.user_id == user.id, SavedArticles.article_id == articleId)).first()
    if saved:
        session.delete(saved)
    else:
        session.add(SavedArticles(user_id=user.id, article_id=articleId))
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
    return RedirectResponse(url=f"/fitness/{articleId}", status_code=303)
