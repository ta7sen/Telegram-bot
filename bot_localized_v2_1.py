import logging
import json
import os
import uuid
import requests
import asyncio
from datetime import datetime, timedelta, timezone
from telegram import Update, ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    CallbackQueryHandler,
    filters,
    ContextTypes,
    ConversationHandler,
)
from telegram.error import Conflict

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

# Constants
PASSWORD = "tahseen2006"
TASKS_FILE = "tasks.json"
USER_DATA_FILE = "user_data.json"
ARCHIVE_FILE = "archive.json"
HABITS_FILE = "habits.json"
SETTINGS_FILE = "settings.json"
NOTES_FILE = "notes.json"
REFLECTIONS_FILE = "reflections.json"
TOKEN = "8243669613:AAFkX6PNWr7j-YnGaFcNdfVOE8r-EnDPRSk"

# Iraq Timezone (UTC+3)
IRAQ_TZ = timezone(timedelta(hours=3))

# Conversation states
(
    AUTH, 
    EDIT_CHOICE, 
    CATEGORY_CHOICE, 
    ADD_TASK_NAME, 
    ADD_TASK_DEADLINE, 
    ADD_TASK_IMPORTANCE, 
    DELETE_TASK,
    PERSONAL_ADD_NAME, 
    PERSONAL_ADD_DEADLINE, 
    PERSONAL_ADD_IMPORTANCE, 
    PERSONAL_DELETE,
    SET_REMINDER_TIME,
    MANAGE_CATEGORIES,
    ADD_CATEGORY,
    REMOVE_CATEGORY,
    HABIT_NAME,
    HABIT_SCHEDULE_TYPE,
    HABIT_CUSTOM_DAYS,
    HABIT_TIME,
    ADD_SUBTASK_NAME,
    DELETE_HABIT,
    # New states for Notes and Settings
    NOTES_CHOICE,
    NOTES_CATEGORY_CHOICE,
    NOTES_TASK_CHOICE,
    NOTES_CONTENT,
    SETTINGS_MENU,
    SET_REFLECTION_TIME,
    SETTINGS_DISPLAY_MODE,
    SET_TASK_LIMIT,
    SET_LANGUAGE,
    # Reflection states
    REFLECTION_ANSWER,
    REFLECTION_RATING,
    MANAGE_QUESTIONS,
    ADD_QUESTION,
    DELETE_QUESTION
) = range(35)

# --- Localization ---
STRINGS = {
    "en": {
        "welcome": "Welcome to the Professional Task Management Bot!",
        "commands": "Commands:",
        "show_list": "/show_list - View tasks by category or all",
        "notes": "/notes - Manage your categorized notes",
        "personal": "/personal - Manage your private tasks",
        "edit": "/edit - Manage shared tasks (Password required)",
        "habits": "/habits - Manage your habits and reminders",
        "categories": "/categories - Add or remove task categories",
        "settings": "/settings - Configure daily reflection and more",
        "archive": "/archive - View completed tasks",
        "cancel_cmd": "/cancel - Cancel any ongoing operation",
        "settings_title": "⚙️ *Settings*",
        "reflection_time": "⏰ *Reflection Time:*",
        "display_mode": "📋 *Your Task Display Mode:*",
        "task_limit": "🔢 *Task Limit:*",
        "show_more_btn": "➕ *Show More Button:*",
        "show_all_btn": "♾️ *Show All Button:*",
        "language": "🌐 *Language:*",
        "change_reflection": "Change Reflection Time",
        "change_display": "Change Task Display Mode",
        "change_limit": "Change Task Limit",
        "toggle_show_more": "Toggle Show More Button",
        "toggle_show_all": "Toggle Show All Button",
        "change_lang": "Change Language",
        "manage_questions": "Manage Reflection Questions",
        "view_reflections": "View Past Reflections",
        "cancel": "Cancel",
        "enabled": "Enabled",
        "disabled": "Disabled",
        "importance": "Importance",
        "deadline": "Deadline",
        "subtasks": "Subtasks",
        "notes_label": "Notes",
        "shared_tasks": "Shared Tasks",
        "personal_tasks": "Your Personal Tasks",
        "no_tasks": "No active tasks found for this selection.",
        "click_details": "Click a task to see details and actions.",
        "show_more": "Show More",
        "show_all": "Show All",
        "task": "Task",
        "remind": "Remind",
        "add_sub": "Add Sub",
        "manage_subs": "Manage Subs",
        "complete_task": "Complete Task",
        "set_reminder": "Set Reminder",
        "back_to_list": "Back to List",
        "lang_updated": "✅ Language updated to English!",
        "limit_updated": "✅ Task limit updated to",
        "toggle_updated": "✅ Updated successfully!",
        "enter_limit": "Enter the maximum number of tasks to show at once (e.g., 5):",
        "invalid_limit": "❌ Invalid number. Please enter a positive integer.",
        "choose_lang": "Choose your language:",
        "choose_mode": "Choose how tasks should appear (only for you):",
        "mode_default": "Default",
        "mode_hide": "Hide Details",
        "mode_compact": "Compact (One-line)",
        "mode_buttons": "Interactive Buttons",
        "mode_updated": "✅ Your task display mode updated to:",
        "reflection_start": "🌅 *Daily Reflection*\n\n",
        "reflection_rate": "On a scale of 1-10, how would you rate your day?",
        "reflection_done": "✅ Thank you for your reflection! Your data has been saved.",
        "invalid_rating": "❌ Please enter a number between 1 and 10.",
        "no_reflections": "You haven't saved any reflections yet.",
        "questions_title": "📝 *Reflection Questions*",
        "add_question": "Add Question",
        "delete_question": "Delete Question",
        "enter_question": "Enter the new reflection question:",
        "select_delete_question": "Select a question to delete:",
        "question_added": "✅ Question added!",
        "question_deleted": "✅ Question deleted!",
        "op_cancelled": "Operation cancelled.",
        "unexpected_error": "An unexpected error occurred. Please try again later.",
        "enter_reflection_time": "Enter new reflection time (HH:MM) in Iraq Time:",
        "invalid_time_format": "❌ Invalid format. Use HH:MM",
        "reflection_time_updated": "✅ Daily reflection time updated to",
        "current_categories": "Current Categories:",
        "what_to_do": "What would you like to do?",
        "add_category": "Add Category",
        "remove_category": "Remove Category",
        "enter_category_name": "Enter the name of the new category:",
        "select_category_remove": "Select a category to remove:",
        "category_added": "Category added!",
        "category_exists": "Category already exists.",
        "category_removed": "Category removed!",
        "category_not_found": "Category not found.",
        "habit_mgmt": "Habit Management:",
        "add_habit": "Add Habit",
        "delete_habit": "Delete Habit",
        "list_habits": "List Habits",
        "enter_habit_name": "Enter habit name:",
        "no_habits_delete": "You have no habits to delete.",
        "select_habit_delete": "Select habit to delete:",
        "no_habits": "You have no habits.",
        "your_habits": "Your Habits:",
        "select_schedule_type": "Select schedule type:",
        "daily": "Daily",
        "weekly": "Weekly",
        "monthly": "Monthly",
        "custom": "Custom",
        "enter_custom_days": "Enter days of week (0-6, where 0 is Sunday), separated by commas (e.g., 1,3,5):",
        "enter_reminder_time": "Enter reminder time (HH:MM) in Iraq Time:",
        "habit_added": "Habit added and scheduled!",
        "habit_deleted": "Habit deleted.",
        "habit_reminder": "🔔 *Habit Reminder:*",
        "select_category_view": "Select category to view:",
        "all_tasks": "All Tasks",
        "notes_mgmt": "Notes Management:",
        "add_note": "Add Note",
        "view_notes": "View Notes",
        "select_note_category": "Select category for the note:",
        "no_notes": "No notes found.",
        "your_notes": "Your Notes:",
        "link_note_task": "Link this note to a task?",
        "general_note": "General Note",
        "enter_note_content": "Enter note content:",
        "note_added": "Note added!",
        "task_completed_archived": "✅ Task completed and archived!",
        "manage_subtasks_for": "Manage subtasks for",
        "enter_subtask_name": "Enter subtask name:",
        "subtask_added": "Subtask added!",
        "enter_password": "Please enter the password to access shared edit mode:",
        "incorrect_password": "Incorrect password. Access denied.",
        "shared_edit_mode": "Shared Edit Mode:",
        "add_shared_task": "Add Shared Task",
        "delete_shared_task": "Delete Shared Task",
        "select_category": "Select category:",
        "adding_to": "Adding to",
        "enter_task_name": "Enter task name:",
        "no_shared_tasks": "No shared tasks in",
        "select_task_delete": "Select task to delete:",
        "enter_deadline": "Enter deadline (YYYY-MM-DD):",
        "enter_importance": "Enter importance:",
        "shared_task_added": "Shared task added!",
        "deleted": "Deleted:",
        "invalid_number": "Invalid number.",
        "invalid_input": "Invalid input.",
        "personal_task_mgmt": "Personal Task Management:",
        "add_personal_task": "Add Personal Task",
        "delete_personal_task": "Delete Personal Task",
        "no_personal_tasks": "No personal tasks in",
        "select_personal_task_delete": "Select personal task from category to delete:",
        "personal_task_added": "Personal task added!",
        "deleted_personal_task": "Deleted personal task:",
        "reminder_set_for": "Reminder set for",
        "reminder_label": "⏰ *Reminder:*",
        "archive_title": "📦 *Archive*",
        "shared_completed": "Shared Completed:",
        "personal_completed": "Personal Completed:",
        "iraq_time": "Iraq Time",
    },
    "ar": {
        "welcome": "مرحباً بك في بوت إدارة المهام الاحترافي!",
        "commands": "الأوامر:",
        "show_list": "/show_list - عرض المهام حسب الفئة أو الكل",
        "notes": "/notes - إدارة ملاحظاتك المصنفة",
        "personal": "/personal - إدارة مهامك الخاصة",
        "edit": "/edit - إدارة المهام المشتركة (يتطلب كلمة مرور)",
        "habits": "/habits - إدارة عاداتك وتذكيراتك",
        "categories": "/categories - إضافة أو إزالة فئات المهام",
        "settings": "/settings - تكوين وقت المراجعة اليومية والمزيد",
        "archive": "/archive - عرض المهام المكتملة",
        "cancel_cmd": "/cancel - إلغاء أي عملية جارية",
        "settings_title": "⚙️ *الإعدادات*",
        "reflection_time": "⏰ *وقت المراجعة:*",
        "display_mode": "📋 *وضع عرض المهام الخاص بك:*",
        "task_limit": "🔢 *حد المهام:*",
        "show_more_btn": "➕ *زر عرض المزيد:*",
        "show_all_btn": "♾️ *زر عرض الكل:*",
        "language": "🌐 *اللغة:*",
        "change_reflection": "تغيير وقت المراجعة",
        "change_display": "تغيير وضع عرض المهام",
        "change_limit": "تغيير حد المهام",
        "toggle_show_more": "تبديل زر عرض المزيد",
        "toggle_show_all": "تبديل زر عرض الكل",
        "change_lang": "تغيير اللغة",
        "manage_questions": "إدارة أسئلة المراجعة",
        "view_reflections": "عرض المراجعات السابقة",
        "cancel": "إلغاء",
        "enabled": "مفعل",
        "disabled": "معطل",
        "importance": "الأهمية",
        "deadline": "الموعد النهائي",
        "subtasks": "المهام الفرعية",
        "notes_label": "الملاحظات",
        "shared_tasks": "المهام المشتركة",
        "personal_tasks": "مهامك الشخصية",
        "no_tasks": "لم يتم العثور على مهام نشطة لهذا الاختيار.",
        "click_details": "انقر على المهمة لرؤية التفاصيل والإجراءات.",
        "show_more": "عرض المزيد",
        "show_all": "عرض الكل",
        "task": "مهمة",
        "remind": "تذكير",
        "add_sub": "إضافة فرعية",
        "manage_subs": "إدارة الفرعية",
        "complete_task": "إكمال المهمة",
        "set_reminder": "ضبط تذكير",
        "back_to_list": "العودة للقائمة",
        "lang_updated": "✅ تم تحديث اللغة إلى العربية!",
        "limit_updated": "✅ تم تحديث حد المهام إلى",
        "toggle_updated": "✅ تم التحديث بنجاح!",
        "enter_limit": "أدخل الحد الأقصى لعدد المهام المراد عرضها في المرة الواحدة (مثلاً: 5):",
        "invalid_limit": "❌ رقم غير صالح. يرجى إدخال عدد صحيح موجب.",
        "choose_lang": "اختر لغتك:",
        "choose_mode": "اختر كيف تظهر المهام (لك فقط):",
        "mode_default": "افتراضي",
        "mode_hide": "إخفاء التفاصيل",
        "mode_compact": "مدمج (سطر واحد)",
        "mode_buttons": "أزرار تفاعلية",
        "mode_updated": "✅ تم تحديث وضع عرض المهام الخاص بك إلى:",
        "reflection_start": "🌅 *المراجعة اليومية*\n\n",
        "reflection_rate": "على مقياس من 1 إلى 10، كيف تقيم يومك؟",
        "reflection_done": "✅ شكراً لمراجعتك! تم حفظ بياناتك.",
        "invalid_rating": "❌ يرجى إدخال رقم بين 1 و 10.",
        "no_reflections": "لم تقم بحفظ أي مراجعات بعد.",
        "questions_title": "📝 *أسئلة المراجعة*",
        "add_question": "إضافة سؤال",
        "delete_question": "حذف سؤال",
        "enter_question": "أدخل سؤال المراجعة الجديد:",
        "select_delete_question": "اختر سؤالاً لحذفه:",
        "question_added": "✅ تم إضافة السؤال!",
        "question_deleted": "✅ تم حذف السؤال!",
        "op_cancelled": "تم إلغاء العملية.",
        "unexpected_error": "حدث خطأ غير متوقع. يرجى المحاولة مرة أخرى لاحقاً.",
        "enter_reflection_time": "أدخل وقت المراجعة الجديد (HH:MM) بتوقيت العراق:",
        "invalid_time_format": "❌ تنسيق غير صالح. استخدم HH:MM",
        "reflection_time_updated": "✅ تم تحديث وقت المراجعة اليومية إلى",
        "current_categories": "الفئات الحالية:",
        "what_to_do": "ماذا تود أن تفعل؟",
        "add_category": "إضافة فئة",
        "remove_category": "إزالة فئة",
        "enter_category_name": "أدخل اسم الفئة الجديدة:",
        "select_category_remove": "اختر فئة لإزالتها:",
        "category_added": "تم إضافة الفئة!",
        "category_exists": "الفئة موجودة بالفعل.",
        "category_removed": "تم إزالة الفئة!",
        "category_not_found": "الفئة غير موجودة.",
        "habit_mgmt": "إدارة العادات:",
        "add_habit": "إضافة عادة",
        "delete_habit": "حذف عادة",
        "list_habits": "قائمة العادات",
        "enter_habit_name": "أدخل اسم العادة:",
        "no_habits_delete": "ليس لديك عادات لحذفها.",
        "select_habit_delete": "اختر العادة المراد حذفها:",
        "no_habits": "ليس لديك عادات.",
        "your_habits": "عاداتك:",
        "select_schedule_type": "اختر نوع الجدول:",
        "daily": "يومي",
        "weekly": "أسبوعي",
        "monthly": "شهري",
        "custom": "مخصص",
        "enter_custom_days": "أدخل أيام الأسبوع (0-6، حيث 0 هو الأحد)، مفصولة بفاصلة (مثلاً: 1,3,5):",
        "enter_reminder_time": "أدخل وقت التذكير (HH:MM) بتوقيت العراق:",
        "habit_added": "تم إضافة العادة وجدولتها!",
        "habit_deleted": "تم حذف العادة.",
        "habit_reminder": "🔔 *تذكير بالعادة:*",
        "select_category_view": "اختر فئة لعرضها:",
        "all_tasks": "كل المهام",
        "notes_mgmt": "إدارة الملاحظات:",
        "add_note": "إضافة ملاحظة",
        "view_notes": "عرض الملاحظات",
        "select_note_category": "اختر فئة للملاحظة:",
        "no_notes": "لم يتم العثور على ملاحظات.",
        "your_notes": "ملاحظاتك:",
        "link_note_task": "هل تود ربط هذه الملاحظة بمهمة؟",
        "general_note": "ملاحظة عامة",
        "enter_note_content": "أدخل محتوى الملاحظة:",
        "note_added": "تم إضافة الملاحظة!",
        "task_completed_archived": "✅ تم إكمال المهمة وأرشفتها!",
        "manage_subtasks_for": "إدارة المهام الفرعية لـ",
        "enter_subtask_name": "أدخل اسم المهمة الفرعية:",
        "subtask_added": "تم إضافة المهمة الفرعية!",
        "enter_password": "يرجى إدخال كلمة المرور للوصول إلى وضع التعديل المشترك:",
        "incorrect_password": "كلمة مرور غير صحيحة. تم رفض الوصول.",
        "shared_edit_mode": "وضع التعديل المشترك:",
        "add_shared_task": "إضافة مهمة مشتركة",
        "delete_shared_task": "حذف مهمة مشتركة",
        "select_category": "اختر الفئة:",
        "adding_to": "إضافة إلى",
        "enter_task_name": "أدخل اسم المهمة:",
        "no_shared_tasks": "لا توجد مهام مشتركة في",
        "select_task_delete": "اختر المهمة المراد حذفها:",
        "enter_deadline": "أدخل الموعد النهائي (YYYY-MM-DD):",
        "enter_importance": "أدخل الأهمية:",
        "shared_task_added": "تم إضافة المهمة المشتركة!",
        "deleted": "تم الحذف:",
        "invalid_number": "رقم غير صالح.",
        "invalid_input": "إدخال غير صالح.",
        "personal_task_mgmt": "إدارة المهام الشخصية:",
        "add_personal_task": "إضافة مهمة شخصية",
        "delete_personal_task": "حذف مهمة شخصية",
        "no_personal_tasks": "لا توجد مهام شخصية في",
        "select_personal_task_delete": "اختر المهمة الشخصية من الفئة لحذفها:",
        "personal_task_added": "تم إضافة المهمة الشخصية!",
        "deleted_personal_task": "تم حذف المهمة الشخصية:",
        "reminder_set_for": "تم ضبط التذكير لـ",
        "reminder_label": "⏰ *تذكير:*",
        "archive_title": "📦 *الأرشيف*",
        "shared_completed": "المهام المشتركة المكتملة:",
        "personal_completed": "المهام الشخصية المكتملة:",
        "iraq_time": "توقيت العراق",
    }
}

def get_str(user_id, key):
    user_data = load_user_data()
    # Default language is now Arabic ("ar")
    lang = user_data.get(str(user_id), {}).get("language", "ar")
    return STRINGS.get(lang, STRINGS["ar"]).get(key, key)

# --- Data Persistence ---
def load_json(filename, default):
    if os.path.exists(filename):
        with open(filename, "r") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                return default
    return default

def save_json(filename, data):
    with open(filename, "w") as f:
        json.dump(data, f, indent=4)

def load_tasks(): return load_json(TASKS_FILE, [])
def load_user_data(): return load_json(USER_DATA_FILE, {})
def load_archive(): return load_json(ARCHIVE_FILE, {})
def load_habits(): return load_json(HABITS_FILE, [])
def load_notes(): return load_json(NOTES_FILE, {})
def load_reflections(): return load_json(REFLECTIONS_FILE, {})
def load_categories():
    settings = load_json(SETTINGS_FILE, {"categories": ["Work", "Personal", "Study", "Urgent", "Other"], "reflection_time": "21:00"})
    return settings.get("categories", ["Work", "Personal", "Study", "Urgent", "Other"])

def load_reflection_questions():
    settings = load_json(SETTINGS_FILE, {})
    return settings.get("reflection_questions", ["How are you feeling about your day?", "What did you achieve?", "What can be improved tomorrow?"])

def save_reflection_questions(questions):
    settings = load_json(SETTINGS_FILE, {})
    settings["reflection_questions"] = questions
    save_json(SETTINGS_FILE, settings)

def save_categories(categories):
    settings = load_json(SETTINGS_FILE, {})
    settings["categories"] = categories
    save_json(SETTINGS_FILE, settings)

def get_iraq_now():
    return datetime.now(IRAQ_TZ)

# --- Formatting ---
def format_task_message(task, index=None, category_tag=False, show_notes=False, user_id=None):
    """Formats a task with bold title and a clean, compatible layout."""
    display_mode = "Default"
    if user_id:
        user_data = load_user_data()
        display_mode = user_data.get(str(user_id), {}).get("display_mode", "Default")
    
    prefix = f"{index}. " if index is not None else ""
    cat_str = f" [{task.get('category', 'N/A')}]" if category_tag else ""
    
    # Subtasks display
    subtasks_str = ""
    subtasks = task.get("subtasks", [])
    if subtasks:
        subtasks_str = f"\n   *{get_str(user_id, 'subtasks')}:*\n"
        for i, st in enumerate(subtasks, 1):
            status = "✅" if st.get("completed") else "⏳"
            subtasks_str += f"   {status} {st['name']}\n"

    importance = task.get('importance', 'N/A')
    deadline = task.get('deadline', 'N/A')
    
    # Notes display
    notes_str = ""
    if show_notes:
        notes = load_notes()
        cat = task.get('category', 'Other')
        task_id = task.get('id')
        cat_notes = notes.get(cat, [])
        task_notes = [n for n in cat_notes if n.get('task_id') == task_id]
        if task_notes:
            notes_str = f"\n   *{get_str(user_id, 'notes_label')}:*\n"
            for n in task_notes:
                notes_str += f"   • {n['content']}\n"

    if display_mode == "Hide Details":
        message = (
            f"{prefix}*{task['name']}*{cat_str}\n"
            f"{subtasks_str}{notes_str}"
        )
    elif display_mode == "Compact (One-line)":
        message = f"{prefix}*{task['name']}*{cat_str} | ⭐ {importance} | 📅 {deadline}\n"
        if subtasks_str or notes_str:
            message += f"{subtasks_str}{notes_str}"
    else: # Default mode
        message = (
            f"{prefix}*{task['name']}*{cat_str}\n"
            f"   ⭐ *{get_str(user_id, 'importance')}:* {importance}\n"
            f"   📅 *{get_str(user_id, 'deadline')}:* {deadline}\n"
            f"{subtasks_str}{notes_str}"
        )
    return message

# --- Handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    await update.message.reply_text(
        f"{get_str(user_id, 'welcome')}\n\n"
        f"{get_str(user_id, 'commands')}\n"
        f"{get_str(user_id, 'show_list')}\n"
        f"{get_str(user_id, 'notes')}\n"
        f"{get_str(user_id, 'personal')}\n"
        f"{get_str(user_id, 'edit')}\n"
        f"{get_str(user_id, 'habits')}\n"
        f"{get_str(user_id, 'categories')}\n"
        f"{get_str(user_id, 'settings')}\n"
        f"{get_str(user_id, 'archive')}\n"
        f"{get_str(user_id, 'cancel_cmd')}"
    )

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    await update.message.reply_text(get_str(user_id, "op_cancelled"), reply_markup=ReplyKeyboardRemove())
    return ConversationHandler.END

# --- Error Handler ---
async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Log the error and handle conflicts."""
    logger.error(msg="Exception while handling an update:", exc_info=context.error)
    
    if isinstance(context.error, Conflict):
        logger.error("Conflict error detected: Another instance of the bot is running.")
        return

    if isinstance(update, Update) and update.effective_message:
        user_id = update.effective_user.id
        try:
            await update.effective_message.reply_text(get_str(user_id, "unexpected_error"))
        except Exception:
            pass

# --- Settings & Reflection ---
async def settings_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    global_settings = load_json(SETTINGS_FILE, {"reflection_time": "21:00"})
    user_data = load_user_data()
    current_time = global_settings.get("reflection_time", "21:00")
    user_settings = user_data.get(str(user_id), {})
    display_mode = user_settings.get("display_mode", "Default")
    task_limit = user_settings.get("task_limit", 5)
    lang = user_settings.get("language", "ar")

    reply_keyboard = [
        [get_str(user_id, "change_reflection"), get_str(user_id, "change_display")],
        [get_str(user_id, "change_limit"), get_str(user_id, "change_lang")],
        [get_str(user_id, "manage_questions"), get_str(user_id, "view_reflections")],
        [get_str(user_id, "cancel")]
    ]
    
    settings_text = (
        f"{get_str(user_id, 'settings_title')}\n\n"
        f"{get_str(user_id, 'reflection_time')} {current_time}\n"
        f"{get_str(user_id, 'display_mode')} {display_mode}\n"
        f"{get_str(user_id, 'task_limit')} {task_limit}\n"
        f"{get_str(user_id, 'language')} {lang.upper()}"
    )
    
    await update.message.reply_text(
        settings_text,
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True),
        parse_mode="Markdown"
    )
    return SETTINGS_MENU

async def handle_settings_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    
    if choice == get_str(user_id, "change_reflection"):
        await update.message.reply_text(get_str(user_id, "enter_reflection_time"), reply_markup=ReplyKeyboardRemove())
        return SET_REFLECTION_TIME
    elif choice == get_str(user_id, "change_display"):
        reply_keyboard = [
            [get_str(user_id, "mode_default"), get_str(user_id, "mode_hide")],
            [get_str(user_id, "mode_compact"), get_str(user_id, "mode_buttons")],
            [get_str(user_id, "cancel")]
        ]
        await update.message.reply_text(
            get_str(user_id, "choose_mode"),
            reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True)
        )
        return SETTINGS_DISPLAY_MODE
    elif choice == get_str(user_id, "change_limit"):
        await update.message.reply_text(get_str(user_id, "enter_limit"), reply_markup=ReplyKeyboardRemove())
        return SET_TASK_LIMIT
    elif choice == get_str(user_id, "change_lang"):
        reply_keyboard = [["English", "العربية"], [get_str(user_id, "cancel")]]
        await update.message.reply_text(
            get_str(user_id, "choose_lang"),
            reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True)
        )
        return SET_LANGUAGE
    elif choice == get_str(user_id, "manage_questions"):
        reply_keyboard = [[get_str(user_id, "add_question"), get_str(user_id, "delete_question")], [get_str(user_id, "cancel")]]
        questions = load_reflection_questions()
        msg = f"{get_str(user_id, 'questions_title')}\n\n"
        for i, q in enumerate(questions, 1):
            msg += f"{i}. {q}\n"
        await update.message.reply_text(msg, reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True), parse_mode="Markdown")
        return MANAGE_QUESTIONS
    elif choice == get_str(user_id, "view_reflections"):
        reflections = load_reflections()
        user_reflections = reflections.get(str(user_id), [])
        if not user_reflections:
            await update.message.reply_text(get_str(user_id, "no_reflections"))
            return ConversationHandler.END
        
        msg = f"📅 *{get_str(user_id, 'view_reflections')}*\n\n"
        for r in user_reflections[-5:]: # Show last 5
            msg += f"🗓 *Date:* {r['date']}\n⭐ *Rating:* {r['rating']}/10\n"
            for q, a in r['answers'].items():
                msg += f"❓ {q}\n💬 {a}\n"
            msg += "-------------------\n"
        await update.message.reply_text(msg, parse_mode="Markdown")
        return ConversationHandler.END
    elif choice == get_str(user_id, "cancel"):
        return await cancel(update, context)
    else:
        return ConversationHandler.END

async def handle_manage_questions(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    if choice == get_str(user_id, "add_question"):
        await update.message.reply_text(get_str(user_id, "enter_question"), reply_markup=ReplyKeyboardRemove())
        return ADD_QUESTION
    elif choice == get_str(user_id, "delete_question"):
        questions = load_reflection_questions()
        reply_keyboard = [[q] for q in questions] + [[get_str(user_id, "cancel")]]
        await update.message.reply_text(get_str(user_id, "select_delete_question"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
        return DELETE_QUESTION
    return await cancel(update, context)

async def add_reflection_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    new_q = update.message.text
    questions = load_reflection_questions()
    questions.append(new_q)
    save_reflection_questions(questions)
    await update.message.reply_text(get_str(update.effective_user.id, "question_added"))
    return ConversationHandler.END

async def delete_reflection_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q_to_del = update.message.text
    questions = load_reflection_questions()
    if q_to_del in questions:
        questions.remove(q_to_del)
        save_reflection_questions(questions)
        await update.message.reply_text(get_str(update.effective_user.id, "question_deleted"))
    return ConversationHandler.END

async def set_reflection_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    time_str = update.message.text
    user_id = update.effective_user.id
    try:
        datetime.strptime(time_str, "%H:%M")
        settings = load_json(SETTINGS_FILE, {})
        settings["reflection_time"] = time_str
        save_json(SETTINGS_FILE, settings)
        schedule_reflection_job(context.application.job_queue, time_str, update.effective_chat.id)
        await update.message.reply_text(f"{get_str(user_id, 'reflection_time_updated')} {time_str}!")
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text(get_str(user_id, "invalid_time_format"))
        return SET_REFLECTION_TIME

def schedule_reflection_job(job_queue, time_str, chat_id):
    if job_queue is None: return
    current_jobs = job_queue.get_jobs_by_name("daily_reflection")
    for job in current_jobs: job.schedule_removal()
    
    h, m = map(int, time_str.split(":"))
    import datetime as dt_module
    time_to_run = dt_module.time(hour=h, minute=m, tzinfo=IRAQ_TZ)
    job_queue.run_daily(daily_reflection_job, time=time_to_run, data={"chat_id": chat_id}, name="daily_reflection")

async def daily_reflection_job(context: ContextTypes.DEFAULT_TYPE):
    chat_id = context.job.data["chat_id"]
    questions = load_reflection_questions()
    if not questions: return
    
    # Start the reflection conversation
    context.user_data["reflection_questions"] = questions
    context.user_data["reflection_answers"] = {}
    context.user_data["current_q_idx"] = 0
    
    await context.bot.send_message(
        chat_id=chat_id,
        text=f"{get_str(chat_id, 'reflection_start')}1. {questions[0]}",
        parse_mode="Markdown"
    )
    context.user_data["in_reflection"] = True

async def handle_reflection_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("in_reflection"): return
    
    user_id = update.effective_user.id
    answer = update.message.text
    questions = context.user_data.get("reflection_questions", [])
    idx = context.user_data.get("current_q_idx", 0)
    
    # Save answer
    context.user_data["reflection_answers"][questions[idx]] = answer
    
    # Next question or rating
    idx += 1
    if idx < len(questions):
        context.user_data["current_q_idx"] = idx
        await update.message.reply_text(f"{idx+1}. {questions[idx]}")
    else:
        await update.message.reply_text(get_str(user_id, "reflection_rate"))
        context.user_data["in_reflection"] = False
        context.user_data["awaiting_rating"] = True

async def handle_reflection_rating(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get("awaiting_rating"): return
    
    user_id = update.effective_user.id
    try:
        rating = int(update.message.text)
        if not (1 <= rating <= 10): raise ValueError
        
        # Save reflection
        reflections = load_reflections()
        if str(user_id) not in reflections: reflections[str(user_id)] = []
        
        reflections[str(user_id)].append({
            "date": str(get_iraq_now().date()),
            "answers": context.user_data.get("reflection_answers", {}),
            "rating": rating,
            "timestamp": str(get_iraq_now())
        })
        save_json(REFLECTIONS_FILE, reflections)
        
        await update.message.reply_text(get_str(user_id, "reflection_done"))
        context.user_data["awaiting_rating"] = False
    except ValueError:
        await update.message.reply_text(get_str(user_id, "invalid_rating"))

# --- Category Management ---
async def categories_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    reply_keyboard = [[get_str(user_id, "add_category"), get_str(user_id, "remove_category"), get_str(user_id, "cancel")]]
    await update.message.reply_text(
        f"{get_str(user_id, 'current_categories')} {', '.join(load_categories())}\n{get_str(user_id, 'what_to_do')}",
        reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True)
    )
    return MANAGE_CATEGORIES

async def handle_category_manage(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    if choice == get_str(user_id, "add_category"):
        await update.message.reply_text(get_str(user_id, "enter_category_name"), reply_markup=ReplyKeyboardRemove())
        return ADD_CATEGORY
    elif choice == get_str(user_id, "remove_category"):
        categories = load_categories()
        reply_keyboard = [[cat] for cat in categories] + [[get_str(user_id, "cancel")]]
        await update.message.reply_text(get_str(user_id, "select_category_remove"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
        return REMOVE_CATEGORY
    else:
        await update.message.reply_text(get_str(user_id, "op_cancelled"), reply_markup=ReplyKeyboardRemove())
        return ConversationHandler.END

async def add_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    new_cat = update.message.text
    user_id = update.effective_user.id
    categories = load_categories()
    if new_cat not in categories:
        categories.append(new_cat)
        save_categories(categories)
        await update.message.reply_text(get_str(user_id, "category_added"))
    else:
        await update.message.reply_text(get_str(user_id, "category_exists"))
    return ConversationHandler.END

async def remove_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    cat_to_remove = update.message.text
    user_id = update.effective_user.id
    if cat_to_remove == get_str(user_id, "cancel"):
        return await cancel(update, context)
    categories = load_categories()
    if cat_to_remove in categories:
        categories.remove(cat_to_remove)
        save_categories(categories)
        await update.message.reply_text(get_str(user_id, "category_removed"))
    else:
        await update.message.reply_text(get_str(user_id, "category_not_found"))
    return ConversationHandler.END

# --- Habits Logic ---
async def habits_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    reply_keyboard = [[get_str(user_id, "add_habit"), get_str(user_id, "delete_habit"), get_str(user_id, "list_habits"), get_str(user_id, "cancel")]]
    await update.message.reply_text(get_str(user_id, "habit_mgmt"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
    return EDIT_CHOICE

async def habit_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    if choice == get_str(user_id, "add_habit"):
        await update.message.reply_text(get_str(user_id, "enter_habit_name"), reply_markup=ReplyKeyboardRemove())
        return HABIT_NAME
    elif choice == get_str(user_id, "delete_habit"):
        habits = load_habits()
        user_id_str = str(update.effective_user.id)
        user_habits = [h for h in habits if h.get("user_id") == user_id_str]
        if not user_habits:
            await update.message.reply_text(get_str(user_id, "no_habits_delete"))
            return ConversationHandler.END
        msg = f"{get_str(user_id, 'select_habit_delete')}\n"
        for i, h in enumerate(user_habits, 1):
            msg += f"{i}. {h['name']} ({h['schedule_type']})\n"
        context.user_data["delete_habits"] = user_habits
        await update.message.reply_text(msg)
        return DELETE_HABIT
    elif choice == get_str(user_id, "list_habits"):
        habits = load_habits()
        user_id_str = str(update.effective_user.id)
        user_habits = [h for h in habits if h.get("user_id") == user_id_str]
        if not user_habits:
            await update.message.reply_text(get_str(user_id, "no_habits"))
        else:
            msg = f"{get_str(user_id, 'your_habits')}\n"
            for h in user_habits:
                msg += f"• *{h['name']}* - {h['schedule_type']} at {h['time']}\n"
            await update.message.reply_text(msg, parse_mode="Markdown")
        return ConversationHandler.END
    return await cancel(update, context)

async def habit_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_habit"] = {"id": str(uuid.uuid4()), "name": update.message.text, "user_id": str(update.effective_user.id)}
    reply_keyboard = [[get_str(user_id, "daily"), get_str(user_id, "weekly"), get_str(user_id, "monthly"), get_str(user_id, "custom")]]
    await update.message.reply_text(get_str(user_id, "select_schedule_type"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
    return HABIT_SCHEDULE_TYPE

async def habit_schedule_type(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    # Map back to English for internal logic
    internal_choice = "Daily" if choice == get_str(user_id, "daily") else \
                      "Weekly" if choice == get_str(user_id, "weekly") else \
                      "Monthly" if choice == get_str(user_id, "monthly") else \
                      "Custom" if choice == get_str(user_id, "custom") else choice
    
    context.user_data["new_habit"]["schedule_type"] = internal_choice
    if internal_choice == "Custom":
        await update.message.reply_text(get_str(user_id, "enter_custom_days"), reply_markup=ReplyKeyboardRemove())
        return HABIT_CUSTOM_DAYS
    await update.message.reply_text(get_str(user_id, "enter_reminder_time"), reply_markup=ReplyKeyboardRemove())
    return HABIT_TIME

async def habit_custom_days(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_habit"]["custom_days"] = update.message.text
    await update.message.reply_text(get_str(user_id, "enter_reminder_time"))
    return HABIT_TIME

async def habit_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    time_str = update.message.text
    user_id = update.effective_user.id
    try:
        datetime.strptime(time_str, "%H:%M")
        context.user_data["new_habit"]["time"] = time_str
        habits = load_habits()
        habits.append(context.user_data["new_habit"])
        save_json(HABITS_FILE, habits)
        schedule_habit_job(context.application.job_queue, context.user_data["new_habit"], update.effective_chat.id)
        await update.message.reply_text(get_str(user_id, "habit_added"))
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text(get_str(user_id, "invalid_time_format"))
        return HABIT_TIME

def schedule_habit_job(job_queue, habit, chat_id):
    if job_queue is None: return
    h, m = map(int, habit["time"].split(":"))
    import datetime as dt_module
    time_to_run = dt_module.time(hour=h, minute=m, tzinfo=IRAQ_TZ)
    if habit["schedule_type"] == "Daily":
        job_queue.run_daily(habit_reminder_job, time=time_to_run, data={"chat_id": chat_id, "habit_name": habit["name"]}, name=f"habit_{habit['id']}")
    elif habit["schedule_type"] == "Weekly":
        job_queue.run_daily(habit_reminder_job, time=time_to_run, days=(0,), data={"chat_id": chat_id, "habit_name": habit["name"]}, name=f"habit_{habit['id']}")
    elif habit["schedule_type"] == "Monthly":
        job_queue.run_monthly(habit_reminder_job, when=time_to_run, day=1, data={"chat_id": chat_id, "habit_name": habit["name"]}, name=f"habit_{habit['id']}")
    elif habit["schedule_type"] == "Custom":
        days = tuple(map(int, habit["custom_days"].split(",")))
        job_queue.run_daily(habit_reminder_job, time=time_to_run, days=days, data={"chat_id": chat_id, "habit_name": habit["name"]}, name=f"habit_{habit['id']}")

async def habit_reminder_job(context: ContextTypes.DEFAULT_TYPE):
    chat_id = context.job.data["chat_id"]
    habit_name = context.job.data["habit_name"]
    await context.bot.send_message(chat_id=chat_id, text=f"{get_str(chat_id, 'habit_reminder')} {habit_name}", parse_mode="Markdown")

async def delete_habit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        index = int(update.message.text) - 1
        user_habits = context.user_data.get("delete_habits", [])
        if 0 <= index < len(user_habits):
            habit_to_del = user_habits[index]
            all_habits = load_habits()
            all_habits = [h for h in all_habits if h["id"] != habit_to_del["id"]]
            save_json(HABITS_FILE, all_habits)
            current_jobs = context.application.job_queue.get_jobs_by_name(f"habit_{habit_to_del['id']}")
            for job in current_jobs: job.schedule_removal()
            await update.message.reply_text(get_str(user_id, "habit_deleted"))
        else: await update.message.reply_text(get_str(user_id, "invalid_number"))
    except ValueError: await update.message.reply_text(get_str(user_id, "invalid_input"))
    return ConversationHandler.END

# --- Task List Logic ---
async def show_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    categories = load_categories()
    reply_keyboard = [[cat] for cat in categories] + [[get_str(user_id, "all_tasks"), get_str(user_id, "cancel")]]
    await update.message.reply_text(get_str(user_id, "select_category_view"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
    return CATEGORY_CHOICE

async def handle_list_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    if choice == get_str(user_id, "cancel"): return await cancel(update, context)
    
    user_data = load_user_data()
    display_mode = user_data.get(str(user_id), {}).get("display_mode", "Default")
    
    tasks, user_data_full = load_tasks(), load_user_data()
    personal_tasks = user_data_full.get(str(user_id), {}).get("personal_tasks", [])
    
    if choice != get_str(user_id, "all_tasks"):
        tasks = [t for t in tasks if t.get("category") == choice]
        personal_tasks = [t for t in personal_tasks if t.get("category") == choice]
    
    if not tasks and not personal_tasks:
        await update.message.reply_text(get_str(user_id, "no_tasks"))
        return ConversationHandler.END

    if display_mode == "Interactive Buttons":
        keyboard = []
        for t in tasks:
            keyboard.append([InlineKeyboardButton(f"🌐 {t['name']}", callback_data=f"view_sh_{t['id']}")])
        for t in personal_tasks:
            keyboard.append([InlineKeyboardButton(f"👤 {t['name']}", callback_data=f"view_pe_{t['id']}")])
        
        await update.message.reply_text(
            f"{get_str(user_id, 'click_details')}",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )
    else:
        if tasks:
            for i, t in enumerate(tasks, 1):
                kb = [[InlineKeyboardButton(get_str(user_id, "complete_task"), callback_data=f"comp_sh_{t['id']}"),
                       InlineKeyboardButton(get_str(user_id, "set_reminder"), callback_data=f"rem_sh_{t['id']}"),
                       InlineKeyboardButton(get_str(user_id, "add_sub"), callback_data=f"sub_sh_{t['id']}")]]
                await update.message.reply_text(format_task_message(t, i, user_id=user_id), reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
        if personal_tasks:
            for i, t in enumerate(personal_tasks, 1):
                kb = [[InlineKeyboardButton(get_str(user_id, "complete_task"), callback_data=f"comp_pe_{t['id']}"),
                       InlineKeyboardButton(get_str(user_id, "set_reminder"), callback_data=f"rem_pe_{t['id']}"),
                       InlineKeyboardButton(get_str(user_id, "add_sub"), callback_data=f"sub_pe_{t['id']}")]]
                await update.message.reply_text(format_task_message(t, i, user_id=user_id), reply_markup=InlineKeyboardMarkup(kb), parse_mode="Markdown")
    return ConversationHandler.END

# --- Notes Logic ---
async def notes_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    reply_keyboard = [[get_str(user_id, "add_note"), get_str(user_id, "view_notes"), get_str(user_id, "cancel")]]
    await update.message.reply_text(get_str(user_id, "notes_mgmt"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
    return NOTES_CHOICE

async def handle_notes_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    if choice == get_str(user_id, "add_note"):
        categories = load_categories()
        reply_keyboard = [[cat] for cat in categories] + [[get_str(user_id, "cancel")]]
        await update.message.reply_text(get_str(user_id, "select_note_category"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
        return NOTES_CATEGORY_CHOICE
    elif choice == get_str(user_id, "view_notes"):
        notes = load_notes()
        if not notes:
            await update.message.reply_text(get_str(user_id, "no_notes"))
            return ConversationHandler.END
        msg = f"{get_str(user_id, 'your_notes')}\n\n"
        for cat, cat_notes in notes.items():
            msg += f"📁 *{cat}*\n"
            for n in cat_notes: msg += f"• {n['content']}\n"
            msg += "\n"
        await update.message.reply_text(msg, parse_mode="Markdown")
        return ConversationHandler.END
    return await cancel(update, context)

async def handle_notes_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    category = update.message.text
    user_id = update.effective_user.id
    if category == get_str(user_id, "cancel"): return await cancel(update, context)
    context.user_data["note_category"] = category
    tasks = [t for t in load_tasks() if t.get("category") == category]
    if tasks:
        reply_keyboard = [[t["name"]] for t in tasks] + [[get_str(user_id, "general_note"), get_str(user_id, "cancel")]]
        await update.message.reply_text(get_str(user_id, "link_note_task"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
        return NOTES_TASK_CHOICE
    else:
        await update.message.reply_text(get_str(user_id, "enter_note_content"), reply_markup=ReplyKeyboardRemove())
        return NOTES_CONTENT

async def handle_notes_task_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    if choice == get_str(user_id, "cancel"): return await cancel(update, context)
    if choice != get_str(user_id, "general_note"):
        tasks = load_tasks()
        for t in tasks:
            if t["name"] == choice:
                context.user_data["note_task_id"] = t["id"]
                break
    await update.message.reply_text(get_str(user_id, "enter_note_content"), reply_markup=ReplyKeyboardRemove())
    return NOTES_CONTENT

async def handle_note_content(update: Update, context: ContextTypes.DEFAULT_TYPE):
    content = update.message.text
    user_id = update.effective_user.id
    category = context.user_data.get("note_category")
    task_id = context.user_data.get("note_task_id")
    notes = load_notes()
    if category not in notes: notes[category] = []
    notes[category].append({"id": str(uuid.uuid4()), "content": content, "task_id": task_id, "timestamp": str(get_iraq_now())})
    save_json(NOTES_FILE, notes)
    await update.message.reply_text(get_str(user_id, "note_added"))
    return ConversationHandler.END

# --- Callback Handlers ---
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = str(update.effective_user.id)
    
    if data.startswith("view_"):
        task_type = "shared" if "view_sh_" in data else "personal"
        task_id = data.replace("view_sh_", "").replace("view_pe_", "")
        
        if task_type == "shared":
            tasks = load_tasks()
            task = next((t for t in tasks if t["id"] == task_id), None)
        else:
            user_data = load_user_data()
            task = next((t for t in user_data.get(user_id, {}).get("personal_tasks", []) if t["id"] == task_id), None)
        
        if task:
            # Show details in Default mode
            detail_msg = format_task_message(task, category_tag=True, show_notes=True, user_id=None)
            type_code = "sh" if task_type == "shared" else "pe"
            kb = [
                [InlineKeyboardButton(get_str(user_id, "complete_task"), callback_data=f"comp_{type_code}_{task_id}")],
                [InlineKeyboardButton(get_str(user_id, "set_reminder"), callback_data=f"rem_{type_code}_{task_id}")],
                [InlineKeyboardButton(get_str(user_id, "add_sub"), callback_data=f"sub_{type_code}_{task_id}")],
                [InlineKeyboardButton(get_str(user_id, "back_to_list"), callback_data="refresh_list")]
            ]
            await query.edit_message_text(detail_msg, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(kb))
        return

    if data.startswith("comp_"):
        task_type = "shared" if "comp_sh_" in data else "personal"
        task_id = data.replace("comp_sh_", "").replace("comp_pe_", "")
        if task_type == "shared":
            tasks = load_tasks()
            task = next((t for t in tasks if t["id"] == task_id), None)
            if task:
                archive = load_archive()
                if "shared" not in archive: archive["shared"] = []
                task["completed_at"] = str(get_iraq_now())
                archive["shared"].append(task)
                save_json(ARCHIVE_FILE, archive)
                tasks = [t for t in tasks if t["id"] != task_id]
                save_json(TASKS_FILE, tasks)
                await query.message.edit_text(get_str(user_id, "task_completed_archived"))
        else:
            user_data = load_user_data()
            tasks = user_data.get(user_id, {}).get("personal_tasks", [])
            task = next((t for t in tasks if t["id"] == task_id), None)
            if task:
                archive = load_archive()
                if user_id not in archive: archive[user_id] = []
                task["completed_at"] = str(get_iraq_now())
                archive[user_id].append(task)
                save_json(ARCHIVE_FILE, archive)
                user_data[user_id]["personal_tasks"] = [t for t in tasks if t["id"] != task_id]
                save_json(USER_DATA_FILE, user_data)
                await query.message.edit_text(get_str(user_id, "task_completed_archived"))
    elif data.startswith("tgl_sub_"):
        parts = data.split("_")
        task_type, task_id, sub_idx = parts[2], parts[3], int(parts[4])
        current_task = None
        if task_type == "sh":
            tasks = load_tasks()
            for t in tasks:
                if t["id"] == task_id:
                    t["subtasks"][sub_idx]["completed"] = not t["subtasks"][sub_idx]["completed"]
                    current_task = t
                    break
            save_json(TASKS_FILE, tasks)
        else:
            user_data = load_user_data()
            for t in user_data[user_id]["personal_tasks"]:
                if t["id"] == task_id:
                    t["subtasks"][sub_idx]["completed"] = not t["subtasks"][sub_idx]["completed"]
                    current_task = t
                    break
            save_json(USER_DATA_FILE, user_data)
        if current_task:
            sub_kb = [[InlineKeyboardButton(f"{'✅' if st.get('completed') else '⏳'} {st['name']}", callback_data=f"tgl_sub_{task_type}_{task_id}_{i}")] for i, st in enumerate(current_task["subtasks"])]
            sub_kb.append([InlineKeyboardButton(get_str(user_id, "back_to_list"), callback_data="refresh_list")])
            await query.edit_message_text(f"{get_str(user_id, 'manage_subtasks_for')} *{current_task['name']}*:", parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(sub_kb))
    elif data == "refresh_list":
        await query.message.reply_text(get_str(user_id, "show_list"))
        await query.message.delete()
    elif data.startswith("sub_"):
        task_type = "shared" if "sub_sh_" in data else "personal"
        task_id = data.replace("sub_sh_", "").replace("sub_pe_", "")
        context.user_data["subtask_target"] = {"type": task_type, "id": task_id}
        await query.message.reply_text(get_str(user_id, "enter_subtask_name"))
        return ADD_SUBTASK_NAME
    elif data.startswith("rem_"):
        task_type = "shared" if "rem_sh_" in data else "personal"
        task_id = data.replace("rem_sh_", "").replace("rem_pe_", "")
        context.user_data["reminder_target"] = {"type": task_type, "id": task_id}
        await query.message.reply_text(f"{get_str(user_id, 'enter_reminder_time')} (YYYY-MM-DD HH:MM):")
        return SET_REMINDER_TIME

async def add_subtask_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sub_name = update.message.text
    user_id = update.effective_user.id
    target = context.user_data.get("subtask_target")
    user_id_str = str(update.effective_user.id)
    if target["type"] == "shared":
        tasks = load_tasks()
        for t in tasks:
            if t["id"] == target["id"]:
                if "subtasks" not in t: t["subtasks"] = []
                t["subtasks"].append({"name": sub_name, "completed": False})
                break
        save_json(TASKS_FILE, tasks)
    else:
        user_data = load_user_data()
        for t in user_data[user_id_str]["personal_tasks"]:
            if t["id"] == target["id"]:
                if "subtasks" not in t: t["subtasks"] = []
                t["subtasks"].append({"name": sub_name, "completed": False})
                break
        save_json(USER_DATA_FILE, user_data)
    await update.message.reply_text(get_str(user_id, "subtask_added"))
    return ConversationHandler.END

# --- Shared Task Edit Logic ---
async def edit_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    user_data = load_user_data()
    if user_data.get(user_id, {}).get("authenticated"): return await show_edit_menu(update)
    await update.message.reply_text(get_str(user_id, "enter_password"))
    return AUTH

async def auth(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    if update.message.text == PASSWORD:
        user_data = load_user_data()
        if user_id not in user_data: user_data[user_id] = {"progress": {}, "personal_tasks": []}
        user_data[user_id]["authenticated"] = True
        save_json(USER_DATA_FILE, user_data)
        return await show_edit_menu(update)
    else:
        await update.message.reply_text(get_str(user_id, "incorrect_password"))
        return ConversationHandler.END

async def show_edit_menu(update: Update):
    user_id = update.effective_user.id
    reply_keyboard = [[get_str(user_id, "add_shared_task"), get_str(user_id, "delete_shared_task"), get_str(user_id, "cancel")]]
    await update.message.reply_text(get_str(user_id, "shared_edit_mode"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
    return EDIT_CHOICE

async def edit_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    context.user_data["edit_action"] = choice
    if choice in [get_str(user_id, "add_shared_task"), get_str(user_id, "delete_shared_task")]:
        categories = load_categories()
        reply_keyboard = [[cat for cat in categories], [get_str(user_id, "cancel")]]
        await update.message.reply_text(get_str(user_id, "select_category"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
        return CATEGORY_CHOICE
    return await cancel(update, context)

async def handle_edit_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    category = update.message.text
    user_id = update.effective_user.id
    if category == get_str(user_id, "cancel"): return await cancel(update, context)
    action = context.user_data.get("edit_action")
    if action == get_str(user_id, "add_shared_task"):
        context.user_data["new_task"] = {"id": str(uuid.uuid4()), "category": category, "subtasks": []}
        await update.message.reply_text(f"{get_str(user_id, 'adding_to')} {category}. {get_str(user_id, 'enter_task_name')}", reply_markup=ReplyKeyboardRemove())
        return ADD_TASK_NAME
    elif action == get_str(user_id, "delete_shared_task"):
        tasks = [t for t in load_tasks() if t.get("category") == category]
        if not tasks:
            await update.message.reply_text(f"{get_str(user_id, 'no_shared_tasks')} {category}.", reply_markup=ReplyKeyboardRemove())
            return ConversationHandler.END
        message = f"{get_str(user_id, 'select_task_delete')} {category}:\n"
        for i, task in enumerate(tasks, 1): message += f"{i}. {task['name']}\n"
        context.user_data["delete_list"] = tasks
        await update.message.reply_text(message, reply_markup=ReplyKeyboardRemove())
        return DELETE_TASK

async def add_task_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_task"]["name"] = update.message.text
    await update.message.reply_text(get_str(user_id, "enter_deadline"))
    return ADD_TASK_DEADLINE

async def add_task_deadline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_task"]["deadline"] = update.message.text
    await update.message.reply_text(get_str(user_id, "enter_importance"))
    return ADD_TASK_IMPORTANCE

async def add_task_importance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_task"]["importance"] = update.message.text
    tasks = load_tasks()
    tasks.append(context.user_data["new_task"])
    save_json(TASKS_FILE, tasks)
    await update.message.reply_text(get_str(user_id, "shared_task_added"))
    return ConversationHandler.END

async def delete_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        index = int(update.message.text) - 1
        delete_list = context.user_data.get("delete_list", [])
        if 0 <= index < len(delete_list):
            task_to_delete = delete_list[index]
            all_tasks = [t for t in load_tasks() if t.get("id") != task_to_delete.get("id")]
            save_json(TASKS_FILE, all_tasks)
            await update.message.reply_text(f"{get_str(user_id, 'deleted')} {task_to_delete['name']}")
        else: await update.message.reply_text(get_str(user_id, "invalid_number"))
    except ValueError: await update.message.reply_text(get_str(user_id, "invalid_input"))
    return ConversationHandler.END

# --- Personal Task Logic ---
async def personal_start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    reply_keyboard = [[get_str(user_id, "add_personal_task"), get_str(user_id, "delete_personal_task"), get_str(user_id, "cancel")]]
    await update.message.reply_text(get_str(user_id, "personal_task_mgmt"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
    return EDIT_CHOICE

async def personal_choice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    choice = update.message.text
    user_id = update.effective_user.id
    context.user_data["personal_action"] = choice
    if choice in [get_str(user_id, "add_personal_task"), get_str(user_id, "delete_personal_task")]:
        categories = load_categories()
        reply_keyboard = [[cat for cat in categories], [get_str(user_id, "cancel")]]
        await update.message.reply_text(get_str(user_id, "select_category"), reply_markup=ReplyKeyboardMarkup(reply_keyboard, one_time_keyboard=True, resize_keyboard=True))
        return CATEGORY_CHOICE
    return await cancel(update, context)

async def handle_personal_category(update: Update, context: ContextTypes.DEFAULT_TYPE):
    category = update.message.text
    user_id = update.effective_user.id
    if category == get_str(user_id, "cancel"): return await cancel(update, context)
    action = context.user_data.get("personal_action")
    user_id_str, user_data = str(update.effective_user.id), load_user_data()
    if action == get_str(user_id, "add_personal_task"):
        context.user_data["new_personal"] = {"id": str(uuid.uuid4()), "category": category, "subtasks": []}
        await update.message.reply_text(f"{get_str(user_id, 'adding_to')} {category}. {get_str(user_id, 'enter_task_name')}", reply_markup=ReplyKeyboardRemove())
        return PERSONAL_ADD_NAME
    elif action == get_str(user_id, "delete_personal_task"):
        tasks = [t for t in user_data.get(user_id_str, {}).get("personal_tasks", []) if t.get("category") == category]
        if not tasks:
            await update.message.reply_text(f"{get_str(user_id, 'no_personal_tasks')} {category}.", reply_markup=ReplyKeyboardRemove())
            return ConversationHandler.END
        message = f"{get_str(user_id, 'select_personal_task_delete')} {category}:\n"
        for i, task in enumerate(tasks, 1): message += f"{i}. {task['name']}\n"
        context.user_data["delete_list_personal"] = tasks
        await update.message.reply_text(message, reply_markup=ReplyKeyboardRemove())
        return PERSONAL_DELETE

async def personal_add_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_personal"]["name"] = update.message.text
    await update.message.reply_text(get_str(user_id, "enter_deadline"))
    return PERSONAL_ADD_DEADLINE

async def personal_add_deadline(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_personal"]["deadline"] = update.message.text
    await update.message.reply_text(get_str(user_id, "enter_importance"))
    return PERSONAL_ADD_IMPORTANCE

async def personal_add_importance(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    context.user_data["new_personal"]["importance"] = update.message.text
    user_id_str, user_data = str(update.effective_user.id), load_user_data()
    if user_id_str not in user_data: user_data[user_id_str] = {"authenticated": False, "display_mode": "Default", "task_limit": 5, "language": "ar", "personal_tasks": []}
    if "personal_tasks" not in user_data[user_id_str]: user_data[user_id_str]["personal_tasks"] = []
    user_data[user_id_str]["personal_tasks"].append(context.user_data["new_personal"])
    save_json(USER_DATA_FILE, user_data)
    await update.message.reply_text(get_str(user_id, "personal_task_added"))
    return ConversationHandler.END

async def personal_delete(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        index = int(update.message.text) - 1
        delete_list = context.user_data.get("delete_list_personal", [])
        if 0 <= index < len(delete_list):
            task_to_delete = delete_list[index]
            user_id_str, user_data = str(update.effective_user.id), load_user_data()
            user_data[user_id_str]["personal_tasks"] = [t for t in user_data[user_id_str]["personal_tasks"] if t["id"] != task_to_delete["id"]]
            save_json(USER_DATA_FILE, user_data)
            await update.message.reply_text(f"{get_str(user_id, 'deleted_personal_task')} {task_to_delete['name']}")
        else: await update.message.reply_text(get_str(user_id, "invalid_number"))
    except ValueError: await update.message.reply_text(get_str(user_id, "invalid_input"))
    return ConversationHandler.END

async def set_reminder_time(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    try:
        time_str, target = update.message.text, context.user_data.get("reminder_target")
        dt = datetime.strptime(time_str, "%Y-%m-%d %H:%M").replace(tzinfo=IRAQ_TZ)
        context.application.job_queue.run_once(reminder_job, when=dt, data={"chat_id": update.effective_chat.id, "task_id": target["id"], "type": target["type"]}, name=f"rem_{target['id']}")
        await update.message.reply_text(f"{get_str(user_id, 'reminder_set_for')} {time_str} {get_str(user_id, 'iraq_time')}!")
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text(f"{get_str(user_id, 'invalid_input')} (YYYY-MM-DD HH:MM)")
        return SET_REMINDER_TIME

async def reminder_job(context: ContextTypes.DEFAULT_TYPE):
    chat_id, task_id, task_type = context.job.data["chat_id"], context.job.data["task_id"], context.job.data["type"]
    task_name = "Unknown Task"
    if task_type == "shared":
        task = next((t for t in load_tasks() if t["id"] == task_id), None)
        if task: task_name = task["name"]
    else:
        user_data = load_user_data()
        # Search all users for this personal task
        for uid in user_data:
            task = next((t for t in user_data[uid].get("personal_tasks", []) if t["id"] == task_id), None)
            if task:
                task_name = task["name"]
                break
    await context.bot.send_message(chat_id=chat_id, text=f"{get_str(chat_id, 'reminder_label')} {task_name}", parse_mode="Markdown")

async def archive_view(update: Update, context: ContextTypes.DEFAULT_TYPE):
    archive, user_id = load_archive(), str(update.effective_user.id)
    user_id_int = update.effective_user.id
    msg = f"{get_str(user_id_int, 'archive_title')}\n\n"
    shared = archive.get("shared", [])
    if shared:
        msg += f"*{get_str(user_id_int, 'shared_completed')}*\n"
        for t in shared[-5:]: msg += f"• {t['name']} (Done: {t.get('completed_at', 'N/A')})\n"
    personal = archive.get(user_id, [])
    if personal:
        msg += f"\n*{get_str(user_id_int, 'personal_completed')}*\n"
        for t in personal[-5:]: msg += f"• {t['name']} (Done: {t.get('completed_at', 'N/A')})\n"
    await update.message.reply_text(msg, parse_mode="Markdown")

async def set_display_mode(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id, mode_text = str(update.effective_user.id), update.message.text
    user_id_int = update.effective_user.id
    if mode_text == get_str(user_id_int, "cancel"): return await cancel(update, context)
    mode_map = {get_str(user_id_int, "mode_default"): "Default", get_str(user_id_int, "mode_hide"): "Hide Details", get_str(user_id_int, "mode_compact"): "Compact (One-line)", get_str(user_id_int, "mode_buttons"): "Interactive Buttons"}
    mode = mode_map.get(mode_text)
    if mode:
        user_data = load_user_data()
        if user_id not in user_data: user_data[user_id] = {"authenticated": False, "display_mode": "Default", "task_limit": 5, "language": "ar", "personal_tasks": []}
        user_data[user_id]["display_mode"] = mode
        save_json(USER_DATA_FILE, user_data)
        await update.message.reply_text(f"{get_str(user_id_int, 'mode_updated')} {mode_text}", reply_markup=ReplyKeyboardRemove())
        return ConversationHandler.END
    return SETTINGS_DISPLAY_MODE

async def set_task_limit(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id, text = str(update.effective_user.id), update.message.text
    user_id_int = update.effective_user.id
    try:
        limit = int(text)
        if limit <= 0: raise ValueError
        user_data = load_user_data()
        if user_id not in user_data: user_data[user_id] = {"authenticated": False, "display_mode": "Default", "task_limit": 5, "language": "ar", "personal_tasks": []}
        user_data[user_id]["task_limit"] = limit
        save_json(USER_DATA_FILE, user_data)
        await update.message.reply_text(f"{get_str(user_id_int, 'limit_updated')} {limit}!", reply_markup=ReplyKeyboardRemove())
        return ConversationHandler.END
    except ValueError:
        await update.message.reply_text(get_str(user_id_int, "invalid_limit"))
        return SET_TASK_LIMIT

async def set_language(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id, choice = str(update.effective_user.id), update.message.text
    user_id_int = update.effective_user.id
    lang_code = "en" if choice == "English" else "ar" if choice == "العربية" else None
    if lang_code:
        user_data = load_user_data()
        if user_id not in user_data: user_data[user_id] = {"authenticated": False, "display_mode": "Default", "task_limit": 5, "language": "ar", "personal_tasks": []}
        user_data[user_id]["language"] = lang_code
        save_json(USER_DATA_FILE, user_data)
        await update.message.reply_text(get_str(user_id_int, "lang_updated"), reply_markup=ReplyKeyboardRemove())
        return ConversationHandler.END
    return SET_LANGUAGE

def main():
    lock_file = "bot.lock"
    if os.path.exists(lock_file):
        with open(lock_file, "r") as f:
            try:
                old_pid = int(f.read().strip())
                os.kill(old_pid, 0)
                print(f"Error: Another instance (PID {old_pid}) is already running.")
                return
            except (ValueError, ProcessLookupError): os.remove(lock_file)
    with open(lock_file, "w") as f: f.write(str(os.getpid()))
    try:
        application = Application.builder().token(TOKEN).build()
        application.add_error_handler(error_handler)
        
        # Reflection Handlers (Global to catch answers)
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, handle_reflection_answer), group=1)
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND & filters.ChatType.PRIVATE, handle_reflection_rating), group=2)

        cat_conv = ConversationHandler(entry_points=[CommandHandler("categories", categories_start)], states={MANAGE_CATEGORIES: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_category_manage)], ADD_CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_category)], REMOVE_CATEGORY: [MessageHandler(filters.TEXT & ~filters.COMMAND, remove_category)]}, fallbacks=[CommandHandler("cancel", cancel)])
        habit_conv = ConversationHandler(entry_points=[CommandHandler("habits", habits_start)], states={EDIT_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, habit_choice)], HABIT_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, habit_name)], HABIT_SCHEDULE_TYPE: [MessageHandler(filters.TEXT & ~filters.COMMAND, habit_schedule_type)], HABIT_CUSTOM_DAYS: [MessageHandler(filters.TEXT & ~filters.COMMAND, habit_custom_days)], HABIT_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, habit_time)], DELETE_HABIT: [MessageHandler(filters.TEXT & ~filters.COMMAND, delete_habit)]}, fallbacks=[CommandHandler("cancel", cancel)])
        show_list_conv = ConversationHandler(entry_points=[CommandHandler("show_list", show_list)], states={CATEGORY_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_list_choice)]}, fallbacks=[CommandHandler("cancel", cancel)])
        notes_conv = ConversationHandler(entry_points=[CommandHandler("notes", notes_start)], states={NOTES_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_notes_choice)], NOTES_CATEGORY_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_notes_category)], NOTES_TASK_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_notes_task_choice)], NOTES_CONTENT: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_note_content)]}, fallbacks=[CommandHandler("cancel", cancel)])
        settings_conv = ConversationHandler(entry_points=[CommandHandler("settings", settings_start)], states={SETTINGS_MENU: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_settings_choice)], SET_REFLECTION_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_reflection_time)], SETTINGS_DISPLAY_MODE: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_display_mode)], SET_TASK_LIMIT: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_task_limit)], SET_LANGUAGE: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_language)], MANAGE_QUESTIONS: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_manage_questions)], ADD_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_reflection_question)], DELETE_QUESTION: [MessageHandler(filters.TEXT & ~filters.COMMAND, delete_reflection_question)]}, fallbacks=[CommandHandler("cancel", cancel)])
        combined_handler = ConversationHandler(entry_points=[CallbackQueryHandler(button_handler, pattern="^(rem_|sub_|view_)")], states={SET_REMINDER_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, set_reminder_time)], ADD_SUBTASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_subtask_name)]}, fallbacks=[CommandHandler("cancel", cancel)], allow_reentry=True)
        shared_conv = ConversationHandler(entry_points=[CommandHandler("edit", edit_start)], states={AUTH: [MessageHandler(filters.TEXT & ~filters.COMMAND, auth)], EDIT_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, edit_choice)], CATEGORY_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_edit_category)], ADD_TASK_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_task_name)], ADD_TASK_DEADLINE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_task_deadline)], ADD_TASK_IMPORTANCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, add_task_importance)], DELETE_TASK: [MessageHandler(filters.TEXT & ~filters.COMMAND, delete_task)]}, fallbacks=[CommandHandler("cancel", cancel)])
        personal_conv = ConversationHandler(entry_points=[CommandHandler("personal", personal_start)], states={EDIT_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, personal_choice)], CATEGORY_CHOICE: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_personal_category)], PERSONAL_ADD_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, personal_add_name)], PERSONAL_ADD_DEADLINE: [MessageHandler(filters.TEXT & ~filters.COMMAND, personal_add_deadline)], PERSONAL_ADD_IMPORTANCE: [MessageHandler(filters.TEXT & ~filters.COMMAND, personal_add_importance)], PERSONAL_DELETE: [MessageHandler(filters.TEXT & ~filters.COMMAND, personal_delete)]}, fallbacks=[CommandHandler("cancel", cancel)])

        application.add_handler(CommandHandler("start", start))
        application.add_handler(cat_conv)
        application.add_handler(habit_conv)
        application.add_handler(show_list_conv)
        application.add_handler(notes_conv)
        application.add_handler(settings_conv)
        application.add_handler(CommandHandler("archive", archive_view))
        application.add_handler(combined_handler)
        application.add_handler(CallbackQueryHandler(button_handler))
        application.add_handler(shared_conv)
        application.add_handler(personal_conv)
        
        print("Bot is starting...")
        application.run_polling(drop_pending_updates=True)
    finally:
        if os.path.exists(lock_file): os.remove(lock_file)

if __name__ == "__main__": main()
