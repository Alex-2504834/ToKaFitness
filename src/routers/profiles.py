from dependencies import RequiredUserDep
from fastapi import APIRouter, Request, UploadFile, File, Form
from fastapi.responses import RedirectResponse
from services.membership import activeSubscription
from utils.guards import checkCsrf
from services.profilePictures import savePicture, removePicture
from sqlmodel import select
from database import SessionDep
from models.content import Articles, SavedArticles, ArticlePurchases
from models.bookings import Bookings, TrainingSessions
from models.plans import Plans
from utils.responses import templates

router = APIRouter()


@router.get("/profile")
def profile(request: Request, user: RequiredUserDep, session: SessionDep):
    saved = session.exec(select(Articles).join(SavedArticles, SavedArticles.article_id == Articles.id).where(SavedArticles.user_id == user.id)).all()
    purchased = session.exec(select(Articles).join(ArticlePurchases, ArticlePurchases.article_id == Articles.id).where(ArticlePurchases.user_id == user.id)).all()
    bookings = session.exec(select(TrainingSessions).join(Bookings, Bookings.session_id == TrainingSessions.id).where(Bookings.user_id == user.id)).all()
    plans = session.exec(select(Plans).where(Plans.user_id == user.id)).all()
    return templates.TemplateResponse(request=request, name="profile.html", context={"title": "My Profile", "saved": saved, "purchased": purchased, "bookings": bookings, "plans": plans, "subscription": activeSubscription(session, user.id)})


@router.post("/profile/picture")
def uploadPicture(request: Request, user: RequiredUserDep, session: SessionDep, picture: UploadFile = File(...), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    savePicture(session, user.id, picture.file)
    return RedirectResponse(url="/profile", status_code=303)


@router.post("/profile/picture/remove")
def deletePicture(request: Request, user: RequiredUserDep, session: SessionDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    removePicture(session, user.id)
    return RedirectResponse(url="/profile", status_code=303)
