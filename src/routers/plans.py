from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import select
from database import SessionDep
from dependencies import RequiredUserDep
from models.plans import Plans, PlanItems
from utils.responses import templates
from utils.guards import checkCsrf, cleanText

router = APIRouter()


def getOwnedPlan(session, planId, userId):
    plan = session.get(Plans, planId)
    if plan is None or plan.user_id != userId:
        raise HTTPException(status_code=404)
    return plan


@router.get("/routine")
def routine(request: Request, session: SessionDep, user: RequiredUserDep, kind: str = "workout"):
    if kind not in ("workout", "eating"):
        kind = "workout"
    plans = session.exec(select(Plans).where(Plans.user_id == user.id, Plans.kind == kind)).all()
    return templates.TemplateResponse(request=request, name="routine.html", context={"title": "My plans", "plans": plans, "kind": kind})


@router.post("/routine")
def createPlan(request: Request, session: SessionDep, user: RequiredUserDep, name: str = Form(...), kind: str = Form(...), csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    if kind not in ("workout", "eating"):
        raise HTTPException(status_code=400)
    plan = Plans(user_id=user.id, name=cleanText(name, 100), kind=kind)
    session.add(plan)
    session.commit()
    session.refresh(plan)
    return RedirectResponse(url=f"/routine/{plan.id}", status_code=303)


@router.get("/routine/{planId}")
def viewPlan(request: Request, planId: int, session: SessionDep, user: RequiredUserDep):
    plan = getOwnedPlan(session, planId, user.id)
    items = session.exec(select(PlanItems).where(PlanItems.plan_id == planId)).all()
    return templates.TemplateResponse(request=request, name="plan.html", context={"title": plan.name, "plan": plan, "items": items, "days": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]})


@router.post("/routine/{planId}/item")
def addPlanItem(request: Request, planId: int, session: SessionDep, user: RequiredUserDep, day: str = Form(...), name: str = Form(...), details: str = Form(...), csrfToken: str = Form(...), itemId: int = Form(0)):
    checkCsrf(request, csrfToken)
    getOwnedPlan(session, planId, user.id)
    if day not in ("Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"):
        raise HTTPException(status_code=400)
    item = session.get(PlanItems, itemId) if itemId else PlanItems(plan_id=planId, day=day, name=name, details=details)
    if item is None or item.plan_id != planId:
        raise HTTPException(status_code=404)
    item.day, item.name, item.details = day, cleanText(name, 100), cleanText(details, 500)
    session.add(item)
    session.commit()
    return RedirectResponse(url=f"/routine/{planId}", status_code=303)


@router.post("/routine/{planId}/remove/{itemId}")
def removePlanItem(request: Request, planId: int, itemId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    getOwnedPlan(session, planId, user.id)
    item = session.get(PlanItems, itemId)
    if item is None or item.plan_id != planId:
        raise HTTPException(status_code=404)
    session.delete(item)
    session.commit()
    return RedirectResponse(url=f"/routine/{planId}", status_code=303)


@router.post("/routine/{planId}/delete")
def deletePlan(request: Request, planId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    plan = getOwnedPlan(session, planId, user.id)
    kind = plan.kind
    for item in session.exec(select(PlanItems).where(PlanItems.plan_id == planId)).all():
        session.delete(item)
    session.flush()
    session.delete(plan)
    session.commit()
    return RedirectResponse(url=f"/routine?kind={kind}", status_code=303)
