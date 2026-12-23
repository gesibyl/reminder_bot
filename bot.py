import re
import asyncio
from datetime import datetime
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from parser import parse_time
import storage
import os
from zoneinfo import ZoneInfo
TZ = ZoneInfo("Europe/Moscow")

TOKEN = os.getenv("BOT_TOKEN")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "Привет! Я бот-напоминалка.\n"
        "Напиши: «через 2 часа выпить воду» или «завтра в 10:00 позвонить маме»\n"
        "Команды: /list — показать напоминания, /delete N — удалить по номеру"
    )

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message is None:
        return

    text = update.message.text
    user_id = update.message.from_user.id

    clean = text.lower().replace("напомни", "", 1).strip()
    when = parse_time(clean)

    if when is None:
        await update.message.reply_text(
            'Не понял время. Напиши, например: "через 2 часа выпить воду" '
            'или "завтра в 10:00 позвонить маме"'
        )
        return

    reminder_text = re.sub(
        r"через\s+\d+\s*(минуту|минуты|минут|часов|часа|час|дней|дня|день)\b",
        "", clean
    ).strip()
    reminder_text = re.sub(
        r"(сегодня|завтра)\s+в\s+\d{1,2}:\d{2}\b", "", reminder_text
    ).strip()

    if not reminder_text:
        reminder_text = "напоминание"

    storage.add(user_id, reminder_text, when.strftime("%Y-%m-%d %H:%M"))
    await update.message.reply_text(
        f"Ок, напомню в {when.strftime('%H:%M')}: {reminder_text}"
    )

async def list_reminders(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    rows = storage.get_all(user_id)
    if not rows:
        await update.message.reply_text("У тебя нет активных напоминаний.")
        return
    lines = [f"{r[0]}. {r[2]} — {r[1]}" for r in rows]
    await update.message.reply_text("Твои напоминания:\n" + "\n".join(lines))

async def delete_reminder(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    if not context.args:
        await update.message.reply_text("Напиши: /delete 1 — где 1 это номер напоминания.")
        return
    try:
        reminder_id = int(context.args[0])
    except ValueError:
        await update.message.reply_text("Номер должен быть числом.")
        return
    storage.delete(user_id, reminder_id)
    await update.message.reply_text(f"Напоминание {reminder_id} удалено.")

async def check_reminders(app):
    while True:
        now = datetime.now(TZ).strftime("%Y-%m-%d %H:%M")
        due = storage.get_due(now)
        for reminder_id, user_id, text in due:
            try:
                await app.bot.send_message(chat_id=user_id, text=f"🔔 Напоминание: {text}")
                storage.mark_sent(reminder_id)
            except Exception as e:
                print(f"Ошибка отправки: {e}")
        await asyncio.sleep(30)

def main():
    storage.init()
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("list", list_reminders))
    app.add_handler(CommandHandler("delete", delete_reminder))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    async def on_startup(app):
        asyncio.create_task(check_reminders(app))

    app.post_init = on_startup
    app.run_polling()

if __name__ == "__main__":
    main()