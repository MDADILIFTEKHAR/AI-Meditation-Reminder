# telegram_bot.py
from telegram import Bot, Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, CallbackQueryHandler
import requests

TOKEN = "8503004547:AAGYG93pBf7ybG5sXkEhDzvj8l4D7zvOMi0"  # Replace with your token
API_URL = "http://127.0.0.1:8000"  # Your FastAPI backend

bot = Bot(token=TOKEN)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "👋 Hello! I'm your Medication Reminder Bot.\n"
        "Use /add <Medicine Name> <Time(HH:MM)> <Dose Info> to add a reminder.\n"
        "Example: /add Paracetamol 08:00 1 tablet"
    )

async def add_med(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        user_id = update.effective_user.id
        name = context.args[0]
        time = context.args[1]
        dose = " ".join(context.args[2:])

        data = {
            "telegram_id": str(user_id),
            "name": name,
            "schedule_time": time,
            "dose_text": dose
        }

        res = requests.post(f"{API_URL}/add_medication", json=data)
        if res.status_code == 200:
            await update.message.reply_text(f"✅ Medicine added: {name} at {time}")
        else:
            await update.message.reply_text("❌ Failed to add medicine (check backend).")

    except Exception:
        await update.message.reply_text("⚠️ Usage: /add <Medicine> <HH:MM> <Dose Info>")

async def mark_taken(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data.split(":")
    dose_id = data[1]
    requests.post(f"{API_URL}/mark_taken/{dose_id}")
    await query.edit_message_text("✅ Dose marked as taken!")

async def send_reminder(telegram_id, med_name, dose_text, dose_id):
    keyboard = [[InlineKeyboardButton("I took it ✅", callback_data=f"taken:{dose_id}")]]
    await bot.send_message(
        chat_id=telegram_id,
        text=f"💊 Time to take *{med_name}*\nDose: {dose_text}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def start_bot():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add_med))
    app.add_handler(CallbackQueryHandler(mark_taken, pattern="^taken:"))

    print("🤖 Telegram bot is running...")
    app.run_polling()

if __name__ == "__main__":
    start_bot()
