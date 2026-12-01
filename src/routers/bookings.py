from calendar import Calendar
from datetime import datetime, timezone, date, timedelta
from fastapi import APIRouter, Request, Form, HTTPException
from fastapi.responses import RedirectResponse
from sqlmodel import select
from sqlalchemy import text
from database import SessionDep
from dependencies import CurrentUserDep, RequiredUserDep
from models.bookings import TrainingSessions, Bookings
from utils.responses import templates
from utils.guards import checkCsrf
from utils.dates import asUtc, localTime

router = APIRouter()


@router.get("/book")
def book(request: Request, session: SessionDep, user: CurrentUserDep, week: str = ""):
    sessions = session.exec(select(TrainingSessions).where(TrainingSessions.start_time > datetime.now(timezone.utc)).order_by(TrainingSessions.start_time)).all()
    bookings = session.exec(select(Bookings)).all()
    available = [(item, max(0, item.capacity - sum(booking.session_id == item.id for booking in bookings)), any(user is not None and booking.user_id == user.id and booking.session_id == item.id for booking in bookings)) for item in sessions]
    today = localTime(datetime.now(timezone.utc)).date()
    try:
        selected = date.fromisoformat(week) if week else today
        start = selected.replace(day=1)
        previous = (start - timedelta(days=1)).replace(day=1)
        following = (start + timedelta(days=32)).replace(day=1)
        weeks = Calendar().monthdatescalendar(start.year, start.month)
    except (ValueError, OverflowError):
        raise HTTPException(status_code=400, detail="Invalid date")
    schedule = [[(day, [entry for entry in available if localTime(entry[0].start_time).date() == day]) for day in days] for days in weeks]
    selectedSessions = [entry for entry in available if localTime(entry[0].start_time).date() == selected]
    return templates.TemplateResponse(request=request, name="book.html", context={"title": "Book", "schedule": schedule, "start": start, "previous": previous, "following": following, "today": today, "selected": selected, "selectedSessions": selectedSessions})


@router.post("/book/{sessionId}")
def createBooking(request: Request, sessionId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    session.exec(text("BEGIN IMMEDIATE"))
    item = session.get(TrainingSessions, sessionId)
    if item is None or asUtc(item.start_time) <= datetime.now(timezone.utc):
        raise HTTPException(status_code=400, detail="Session unavailable")
    bookings = session.exec(select(Bookings).where(Bookings.session_id == sessionId)).all()
    if any(booking.user_id == user.id for booking in bookings):
        return RedirectResponse(url=f"/book?week={localTime(item.start_time).date().isoformat()}", status_code=303)
    if len(bookings) >= item.capacity:
        raise HTTPException(status_code=409, detail="Session is full")
    session.add(Bookings(user_id=user.id, session_id=sessionId))
    session.commit()
    return RedirectResponse(url=f"/book?week={localTime(item.start_time).date().isoformat()}", status_code=303)


@router.post("/book/{sessionId}/cancel")
def cancelBooking(request: Request, sessionId: int, session: SessionDep, user: RequiredUserDep, csrfToken: str = Form(...)):
    checkCsrf(request, csrfToken)
    booking = session.exec(select(Bookings).where(Bookings.user_id == user.id, Bookings.session_id == sessionId)).first()
    item = session.get(TrainingSessions, sessionId)
    if booking:
        session.delete(booking)
        session.commit()
    return RedirectResponse(url=f"/book?week={localTime(item.start_time).date().isoformat()}" if item else "/book", status_code=303)
