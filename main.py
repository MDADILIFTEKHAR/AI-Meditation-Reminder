# main.py
from fastapi import FastAPI
from database import Base, engine, SessionLocal
from models import User, Medication, DoseLog
from scheduler import schedule_reminders
from telegram_bot import start_bot
from datetime import datetime
import threading
import uvicorn

app = FastAPI()
Base.metadata.create_all(bind=engine)

@app.post("/add_medication")
def add_medication(data: dict):
    db = SessionLocal()
    telegram_id = data["telegram_id"]
    user = db.query(User).filter_by(telegram_id=telegram_id).first()
    if not user:
        user = User(name="User", telegram_id=telegram_id)
        db.add(user)
        db.commit()
        db.refresh(user)

    med = Medication(
        user_id=user.id,
        name=data["name"],
        dose_text=data["dose_text"],
        schedule_time=data["schedule_time"]
    )
    db.add(med)
    db.commit()
    db.refresh(med)

    schedule_reminders()  # update schedule after adding new med
    return {"message": "Medication added"}

@app.post("/mark_taken/{dose_id}")
def mark_taken(dose_id: int):
    db = SessionLocal()
    dose = db.query(DoseLog).filter_by(id=dose_id).first()
    if dose:
        dose.taken_time = datetime.utcnow()
        dose.status = "taken"
        db.commit()
    return {"message": "Dose marked as taken"}

def run_backend():
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=False)

def run_scheduler():
    schedule_reminders()  # starts APScheduler loop

def run_bot():
    start_bot()  # starts telegram polling

if __name__ == "__main__":
    # Run everything in parallel threads
    threading.Thread(target=run_bot, daemon=True).start()
    threading.Thread(target=run_scheduler, daemon=True).start()
    run_backend()
