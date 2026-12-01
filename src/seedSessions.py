import sys
from sqlmodel import Session, select
from database import engine, createDatabaseAndTables
from services.catalog import addSampleSessions
from models.bookings import TrainingSessions, Bookings
from utils.dates import localTime


if __name__ == "__main__":
    createDatabaseAndTables()
    with Session(engine) as session:
        booked = {item.session_id for item in session.exec(select(Bookings)).all()}
        sessions = session.exec(select(TrainingSessions)).all()
        for item in sessions:
            if "--replace-demo" in sys.argv and item.id not in booked and item.name == "Personal training" and item.capacity == 1 and item.duration == 60 and item.price_pence == 3000:
                if localTime(item.start_time).hour == 10 and localTime(item.start_time).minute == 0:
                    session.delete(item)
        session.flush()
        addSampleSessions(session)
        session.commit()
