from datetime import datetime, timedelta, timezone
from sqlmodel import Session, select
from database import engine
from models.content import Articles
from models.bookings import TrainingSessions
from utils.dates import asUtc


def seedContent():
    with Session(engine) as session:
        if session.exec(select(Articles)).first() is None:
            session.add_all([
                Articles(title="Getting started with strength training", category="fitness", summary="A practical introduction to resistance training.", body="Start with movements you can perform comfortably, such as a squat to a chair, a wall push-up and a supported row. Begin with light resistance and practise controlled technique. Leave time to recover between sessions and increase difficulty gradually. Stop if you experience pain or dizziness.", image="strength.png"),
                Articles(title="Eating well on a budget", category="nutrition", summary="Simple ways to plan balanced meals.", body="Plan meals before shopping and check what you already have. Frozen vegetables, beans, lentils and oats can be affordable options. Include a variety of fruit, vegetables, protein sources and whole grains. Prepare portions in advance and store them safely.", image="nutrition.png"),
                Articles(title="Why recovery matters", category="recovery", summary="Make rest part of your training routine.", body="Rest helps you recover between workouts. Aim for a consistent sleep routine, drink water regularly and choose gentle movement on lighter days. Adjust your training if fatigue persists. Seek professional advice for persistent pain or unusual symptoms.", image="recovery.png"),
                Articles(title="Planning your strength sessions", category="fitness", summary="A structured guide to building a weekly training plan.", body="Choose two or three training days that fit your schedule. Include movements for the major muscle groups, record the resistance and repetitions you complete, and review your progress weekly. Increase only one aspect at a time when technique remains comfortable. Allow recovery between demanding sessions.", image="workout.png", price_pence=499)
            ])
        if session.exec(select(TrainingSessions)).first() is None:
            addSampleSessions(session)
        session.commit()


def addSampleSessions(session):
    tomorrow = datetime.now().date() + timedelta(days=1)
    options = [("Personal training", 9, 60, 1, 3000), ("Fitness consultation", 12, 30, 1, 1500), ("Strength training", 17, 45, 4, 1800), ("Mobility session", 10, 45, 6, 1200), ("Personal training", 16, 60, 1, 3000)]
    existing = session.exec(select(TrainingSessions)).all()
    occupied = [(asUtc(item.start_time), asUtc(item.start_time) + timedelta(minutes=item.duration)) for item in existing]
    for day in range(28):
        if day % 7 == 6:
            continue
        for index in ([day % len(options), (day + 2) % len(options)] if day % 3 == 0 else [day % len(options)]):
            name, hour, duration, capacity, price = options[index]
            start = datetime.combine(tomorrow + timedelta(days=day), datetime.min.time()).replace(hour=hour).astimezone(timezone.utc)
            end = start + timedelta(minutes=duration)
            if not any(start < otherEnd and end > otherStart for otherStart, otherEnd in occupied):
                session.add(TrainingSessions(name=name, start_time=start, duration=duration, capacity=capacity, price_pence=price))
                occupied.append((start, end))
