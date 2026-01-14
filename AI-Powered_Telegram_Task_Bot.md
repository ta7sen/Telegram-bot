# AI-Powered Telegram Task Bot

This bot helps you manage your daily tasks and provides AI-generated summaries and notifications.

## Features
- **Task Management**: Add, list, and complete tasks.
- **AI Integration**: Get daily briefings and task prioritization using AI.
- **Daily Notifications**: Receive a summary of your tasks at a scheduled time every day.

## Deployment Instructions (Zero-Work Hosting)

The easiest way to host this bot 24/7 is using **Render**.

### 1. Prepare for Deployment

1.  **Create a GitHub Repository**: Upload all the files (`bot.py`, `database.py`, `ai_service.py`, `requirements.txt`, `Procfile`, `tasks.db`) to a new GitHub repository.
2.  **Configuration**: Your API keys are already hardcoded in the files.

### 2. Deploy to Render

1.  Go to [Render](https://render.com/) and create a free account.
2.  Click **New +** and select **Web Service**.
3.  Connect your GitHub repository.
4.  **Settings**:
    *   **Runtime**: Python 3
    *   **Build Command**: `pip install -r requirements.txt`
    *   **Start Command**: `python bot.py`
    *   **Plan**: Free
5.  Click **Create Web Service**.

Render will give you a URL (e.g., `https://my-bot.onrender.com`). The bot will automatically detect this and switch to "Webhook mode" to stay online 24/7.

### 3. Running Locally

1.  Install dependencies: `pip install -r requirements.txt`.
2.  Run the bot: `python bot.py`.

## Bot Commands
- `/start` - Initialize the bot and see instructions.
- `/add <task>` - Add a new task.
- `/list` - View all pending tasks.
- `/done <id>` - Mark a task as completed.
- `/ai` - Get an instant AI summary.
- `/set_time <HH:MM>` - Set your daily notification time.
