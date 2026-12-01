from datetime import datetime, timezone
from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import select
from database import SessionDep
from dependencies import RequiredUserDep
from models.content import Articles, ArticlePurchases, SavedArticles
from models.bookings import TrainingSessions, Bookings
from utils.responses import templates
from utils.guards import checkCsrf, checkAdmin, cleanText

router = APIRouter()


@router.get("/admin")
def admin(request: Request, session: SessionDep, user: RequiredUserDep):
    checkAdmin(user, session)
    return templates.TemplateResponse(request=request, name="admin.html", context={"title": "Administration", "articles": session.exec(select(Articles)).all(), "sessions": session.exec(select(TrainingSessions)).all(), "bookings": session.exec(select(Bookings)).all()})


@router.post("/admin/article")
def editArticle(request: Request, session: SessionDep, user: RequiredUserDep, title: str = Form(...), category: str = Form(...), summary: str = Form(...), body: str = Form(...), price: int = Form(0), articleId: int = Form(0), csrfToken: str = Form(...)):
    checkAdmin(user, session)
    checkCsrf(request, csrfToken)
    if category not in ("fitness", "nutrition", "recovery") or not 0 <= price <= 100000:
        raise HTTPException(status_code=400)
    item = session.get(Articles, articleId) if articleId else Articles(title=title, category=category, summary=summary, body=body)
    if item is None:
        raise HTTPException(status_code=404)
    item.title, item.category, item.summary, item.body, item.price_pence = cleanText(title, 150), category, cleanText(summary, 500), cleanText(body, 30000), price
    session.add(item)
    session.commit()
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/article/{articleId}/delete")
def deleteArticle(request: Request, articleId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkAdmin(user, session)
    checkCsrf(request, csrfToken)
    item = session.get(Articles, articleId)
    if item is None:
        raise HTTPException(status_code=404)
    if session.exec(select(ArticlePurchases).where(ArticlePurchases.article_id == articleId)).first():
        raise HTTPException(status_code=409, detail="Purchased content cannot be deleted")
    for saved in session.exec(select(SavedArticles).where(SavedArticles.article_id == articleId)).all():
        session.delete(saved)
    session.flush()
    session.delete(item)
    session.commit()
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/session")
def addSession(request: Request, session: SessionDep, user: RequiredUserDep, name: str = Form(...), start: str = Form(...), duration: int = Form(...), capacity: int = Form(...), price: int = Form(...), csrfToken: str = Form(...)):
    checkAdmin(user, session)
    checkCsrf(request, csrfToken)
    try:
        startTime = datetime.fromisoformat(start)
        if startTime.tzinfo is not None:
            raise ValueError("Expected local time")
        startTime = startTime.astimezone(timezone.utc)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date")
    if startTime <= datetime.now(timezone.utc) or not 1 <= capacity <= 100 or not 15 <= duration <= 180 or not 0 <= price <= 100000:
        raise HTTPException(status_code=400, detail="Invalid session")
    session.add(TrainingSessions(name=cleanText(name, 100), start_time=startTime, duration=duration, capacity=capacity, price_pence=price))
    session.commit()
    return RedirectResponse(url="/admin", status_code=303)
