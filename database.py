import sqlite3
from datetime import datetime

class Database:
    def __init__(self, db_name="tasks.db"):
        self.conn = sqlite3.connect(db_name, check_same_thread=False)
        self.create_tables()

    def create_tables(self):
        with self.conn:
            # In SQLite, INTEGER PRIMARY KEY is automatically AUTOINCREMENT
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    notification_time TEXT DEFAULT '09:00'
                )
            """)
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER,
                    description TEXT,
                    status TEXT DEFAULT 'pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (user_id) REFERENCES users (user_id)
                )
            """)

    def add_user(self, user_id):
        with self.conn:
            self.conn.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (user_id,))

    def set_notification_time(self, user_id, time_str):
        with self.conn:
            self.conn.execute("UPDATE users SET notification_time = ? WHERE user_id = ?", (time_str, user_id))

    def get_user_settings(self, user_id):
        cursor = self.conn.cursor()
        cursor.execute("SELECT notification_time FROM users WHERE user_id = ?", (user_id,))
        return cursor.fetchone()

    def add_task(self, user_id, description):
        with self.conn:
            self.conn.execute("INSERT INTO tasks (user_id, description) VALUES (?, ?)", (user_id, description))

    def get_tasks(self, user_id, status='pending'):
        cursor = self.conn.cursor()
        cursor.execute("SELECT id, description, created_at FROM tasks WHERE user_id = ? AND status = ?", (user_id, status))
        return cursor.fetchall()

    def mark_task_done(self, task_id, user_id):
        with self.conn:
            self.conn.execute("UPDATE tasks SET status = 'done' WHERE id = ? AND user_id = ?", (task_id, user_id))

    def delete_task(self, task_id, user_id):
        with self.conn:
            self.conn.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))

    def get_all_users(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT user_id, notification_time FROM users")
        return cursor.fetchall()
