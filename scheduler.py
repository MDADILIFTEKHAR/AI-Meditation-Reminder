# scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from database import SessionLocal
from models import User, Medication, DoseLog
from telegram_bot import send_reminder

scheduler = BackgroundScheduler()

def schedule_reminders():
    db: Session = SessionLocal()
    meds = db.query(Medication).all()
    for med in meds:
        hh, mm = map(int, med.schedule_time.split(":"))
        scheduler.add_job(
            send_med_reminder,
            'cron',
            hour=hh, minute=mm,
            args=[med.id],
            id=f"med_{med.id}",
            replace_existing=True
        )
    db.close()
    print("✅ Schedules loaded!")

def send_med_reminder(med_id):
    db: Session = SessionLocal()
    med = db.query(Medication).filter_by(id=med_id).first()
    user = db.query(User).filter_by(id=med.user_id).first()
    dose_log = DoseLog(medication_id=med.id, scheduled_time=datetime.utcnow(), status="pending")
    db.add(dose_log)
    db.commit()
    send_reminder(user.telegram_id, med.name, med.dose_text, dose_log.id)
    db.close()

scheduler.start()
