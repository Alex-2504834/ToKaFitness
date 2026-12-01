from datetime import datetime, timezone
from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlmodel import select
from database import SessionDep
from dependencies import RequiredUserDep
from models.content import Articles, ArticlePurchases
from models.membership import Subscriptions
from services.membership import activeSubscription, nextBillingDate, subscriptionPrice
from utils.responses import templates
from utils.guards import checkCsrf

router = APIRouter()


@router.get("/checkout")
def checkout(request: Request, session: SessionDep, user: RequiredUserDep, articleId: int = 0):
    article = session.get(Articles, articleId) if articleId else None
    if articleId and (article is None or not article.price_pence):
        raise HTTPException(status_code=404)
    subscription = activeSubscription(session, user.id)
    purchased = article is not None and session.exec(select(ArticlePurchases).where(ArticlePurchases.user_id == user.id, ArticlePurchases.article_id == articleId)).first() is not None
    return templates.TemplateResponse(request=request, name="checkout.html", context={"title": "Content access", "article": article, "subscription": subscription, "purchased": purchased, "price": subscriptionPrice, "billingDate": nextBillingDate(datetime.now(timezone.utc))})


@router.get("/checkout/payment")
def payment(request: Request, session: SessionDep, user: RequiredUserDep, choice: str, articleId: int = 0):
    article = session.get(Articles, articleId) if articleId else None
    if choice not in ("article", "subscription") or (articleId and (article is None or not article.price_pence)) or (choice == "article" and article is None):
        raise HTTPException(status_code=400)
    subscription = activeSubscription(session, user.id)
    purchased = article is not None and session.exec(select(ArticlePurchases).where(ArticlePurchases.user_id == user.id, ArticlePurchases.article_id == articleId)).first() is not None
    if choice == "article" and (purchased or subscription):
        return RedirectResponse(url=f"/fitness/{articleId}", status_code=303)
    if choice == "subscription" and subscription and subscription.auto_renew:
        return RedirectResponse(url="/profile", status_code=303)
    price = article.price_pence if choice == "article" else (0 if subscription else subscriptionPrice)
    billingDate = subscription.expires_at if subscription else nextBillingDate(datetime.now(timezone.utc))
    return templates.TemplateResponse(request=request, name="payment.html", context={"title": "Checkout", "article": article, "choice": choice, "price": price, "billingDate": billingDate, "monthlyPrice": subscriptionPrice})


@router.post("/checkout")
def completeCheckout(request: Request, session: SessionDep, user: RequiredUserDep, choice: str = Form(...), articleId: int = Form(0), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    article = session.get(Articles, articleId) if articleId else None
    if articleId and (article is None or not article.price_pence):
        raise HTTPException(status_code=404)
    subscription = activeSubscription(session, user.id)
    if choice == "article" and article is not None:
        if not subscription:
            session.add(ArticlePurchases(user_id=user.id, article_id=articleId))
    elif choice == "subscription":
        if subscription is None:
            item = session.get(Subscriptions, user.id) or Subscriptions(user_id=user.id, expires_at=nextBillingDate(datetime.now(timezone.utc)))
            item.expires_at = nextBillingDate(datetime.now(timezone.utc))
            item.auto_renew = True
            session.add(item)
        elif not subscription.auto_renew:
            subscription.auto_renew = True
            session.add(subscription)
    else:
        raise HTTPException(status_code=400)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
    return RedirectResponse(url=f"/fitness/{articleId}" if articleId else "/profile", status_code=303)


@router.post("/subscription/cancel")
def cancelSubscription(request: Request, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    item = activeSubscription(session, user.id)
    if item:
        item.auto_renew = False
        session.add(item)
        session.commit()
    return RedirectResponse(url="/profile", status_code=303)
