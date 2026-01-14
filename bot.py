import logging
import os
from datetime import time
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from database import Database
from ai_service import AIService

# Enable logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)

db = Database()
ai = AIService()

# User provided Telegram Bot Token
TELEGRAM_BOT_TOKEN = "8243669613:AAFkX6PNWr7j-YnGaFcNdfVOE8r-EnDPRSk"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    db.add_user(user_id)
    
    welcome_text = (
        "👋 Welcome to your AI Task Assistant!\n\n"
        "I can help you manage your tasks and send you daily AI-powered summaries.\n\n"
        "Commands:\n"
        "/add <task> - Add a new task\n"
        "/list - Show your pending tasks\n"
        "/done <id> - Mark a task as completed\n"
        "/ai - Get an AI summary and prioritization\n"
        "/set_time <HH:MM> - Set your daily notification time (e.g., /set_time 08:30)\n"
        "/help - Show this message"
    )
    await update.message.reply_text(welcome_text)

async def add_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    description = " ".join(context.args)
    
    if not description:
        await update.message.reply_text("Please provide a task description. Example: /add Buy groceries")
        return

    db.add_task(user_id, description)
    await update.message.reply_text(f"✅ Task added: {description}")

async def list_tasks(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    tasks = db.get_tasks(user_id)
    
    if not tasks:
        await update.message.reply_text("You have no pending tasks! 🎉")
        return

    message = "📋 *Your Pending Tasks:*\n\n"
    for task in tasks:
        message += f"ID {task[0]}: {task[1]}\n"
    
    await update.message.reply_text(message, parse_mode='Markdown')

async def done_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not context.args:
        await update.message.reply_text("Please provide the task ID. Example: /done 1")
        return

    try:
        task_id = int(context.args[0])
        db.mark_task_done(task_id, user_id)
        await update.message.reply_text(f"✅ Task {task_id} marked as done!")
    except ValueError:
        await update.message.reply_text("Invalid task ID. Please provide a number.")

async def ai_summary(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    tasks = db.get_tasks(user_id)
    
    await update.message.reply_text("🤖 Thinking... Let me analyze your tasks.")
    summary = ai.generate_daily_summary(tasks)
    await update.message.reply_text(summary)

async def set_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if not context.args:
        await update.message.reply_text("Please provide a time in HH:MM format. Example: /set_time 09:00")
        return

    time_str = context.args[0]
    try:
        h, m = map(int, time_str.split(':'))
        if not (0 <= h < 24 and 0 <= m < 60):
            raise ValueError
        
        db.set_notification_time(user_id, time_str)
        
        remove_job_if_exists(str(user_id), context)
        context.job_queue.run_daily(
            daily_notification,
            time(hour=h, minute=m),
            user_id=user_id,
            name=str(user_id)
        )
        
        await update.message.reply_text(f"⏰ Daily notification time set to {time_str}")
    except ValueError:
        await update.message.reply_text("Invalid time format. Please use HH:MM (24-hour format).")

def remove_job_if_exists(name: str, context: ContextTypes.DEFAULT_TYPE) -> bool:
    current_jobs = context.job_queue.get_jobs_by_name(name)
    if not current_jobs:
        return False
    for job in current_jobs:
        job.schedule_removal()
    return True

async def daily_notification(context: ContextTypes.DEFAULT_TYPE):
    job = context.job
    user_id = job.user_id
    tasks = db.get_tasks(user_id)
    
    if tasks:
        summary = ai.generate_daily_summary(tasks)
        await context.bot.send_message(chat_id=user_id, text=f"☀️ *Good Morning!*\n\n{summary}", parse_mode='Markdown')

async def post_init(application):
    users = db.get_all_users()
    for user_id, time_str in users:
        try:
            h, m = map(int, time_str.split(':'))
            application.job_queue.run_daily(
                daily_notification,
                time(hour=h, minute=m),
                user_id=user_id,
                name=str(user_id)
            )
            logging.info(f"Scheduled daily job for {user_id} at {time_str}")
        except Exception as e:
            logging.error(f"Failed to schedule job for {user_id}: {e}")

def main():
    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).post_init(post_init).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", start))
    application.add_handler(CommandHandler("add", add_task))
    application.add_handler(CommandHandler("list", list_tasks))
    application.add_handler(CommandHandler("done", done_task))
    application.add_handler(CommandHandler("ai", ai_summary))
    application.add_handler(CommandHandler("set_time", set_time))

    # Check if we are on a hosting platform that provides a PORT
    port = int(os.environ.get("PORT", 8080))
    url = os.environ.get("RENDER_EXTERNAL_URL") # Render specific

    if url:
        # Webhook mode
        print(f"Starting bot in Webhook mode on port {port} with URL {url}")
        application.run_webhook(
            listen="0.0.0.0",
            port=port,
            url_path=TELEGRAM_BOT_TOKEN,
            webhook_url=f"{url}/{TELEGRAM_BOT_TOKEN}"
        )
    else:
        # Polling mode (local)
        print("Starting bot in Polling mode...")
        application.run_polling()

if __name__ == '__main__':
    main()
