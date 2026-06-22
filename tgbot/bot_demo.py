"""
Zertex.ai Bot — AI-платформа цифрового наставничества
"""

import os
import json
import logging
from datetime import datetime, time, timedelta, timezone
from dotenv import load_dotenv
from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup,
    KeyboardButton, ReplyKeyboardRemove
)
from telegram.ext import (
    Application, CommandHandler, MessageHandler, CallbackQueryHandler,
    ConversationHandler, filters, ContextTypes
)
from apscheduler.schedulers.asyncio import AsyncIOScheduler
import anthropic

import importlib.util as _ilib

EUROGLASS_DIR = os.environ.get(
    "EUROGLASS_DIR",
    os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'backend', 'app', 'data', 'equipment', 'euroglass')
)

_EUROGLASS_FILES = [
    ("1", "eq_01_northglass"), ("2", "eq_02_bottero"), ("3", "eq_03_hantech_xc3ma"),
    ("4", "eq_04_hantech_hqx"), ("5", "eq_05_fisa_glass"), ("6", "eq_06_forel_line"),
    ("7", "eq_07_lizw2020_old"), ("8", "eq_08_manual_extruder"), ("9", "eq_09_hantech_edge"),
    ("10", "eq_10_hantech_wash"), ("11", "eq_11_lizw2020"), ("12", "eq_12_butyl_extruder"),
    ("13", "eq_13_desiccant"), ("14", "eq_14_vacuum_crane"), ("15", "eq_15_forel_ap"),
    ("16", "eq_16_forel_sr"),
]

def _load_equipment_list():
    result = {}
    for eq_id, fname in _EUROGLASS_FILES:
        try:
            path = os.path.join(EUROGLASS_DIR, f"{fname}.py")
            spec = _ilib.spec_from_file_location(fname, path)
            mod = _ilib.module_from_spec(spec)
            spec.loader.exec_module(mod)
            result[eq_id] = mod.EQUIPMENT
        except Exception as e:
            logging.error(f"Failed to load {fname}: {e}")
    return result

EQUIPMENT_LIST = _load_equipment_list()

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# ─── Конфигурация ────────────────────────────────────────────────────────────
BOT_TOKEN = os.getenv("BOT_TOKEN", "REPLACE_WITH_BOT_TOKEN")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "REPLACE_WITH_ANTHROPIC_KEY")
MANAGER_PHONE = os.getenv("MANAGER_PHONE", "+77019133121")  # Батима Шакировна
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "REPLACE_WITH_OPENAI_KEY")

COMPANY_NAMES = {
    "company_1": "🏢 ТОО EuroGlass",
    "company_2": "🏢 Zertex Digital Solutions"
}

# Авторизованные сотрудники
AUTHORIZED_USERS = {
    # --- Компания №1: Первая компания ---
    "+77019133121": {"name": "Батима", "role": "manager", "company": "ТОО EuroGlass", "equipment": ["1", "2", "3"]},
    "+77777777771": {"name": "Ербол", "role": "mechanic", "company": "ТОО EuroGlass", "equipment": ["4", "5"]},
    "+77777777772": {"name": "Досбол", "role": "mechanic", "company": "ТОО EuroGlass", "equipment": ["4", "5"]},
    
    # --- Компания №2: Вторая компания ---
    "+77777777773": {"name": "Арман", "role": "mechanic", "company": "Zertex Digital Solutions", "equipment": ["8", "9"]},
    "+77777777774": {"name": "Ерлан", "role": "mechanic", "company": "Zertex Digital Solutions", "equipment": ["8", "9"]},
}

# Роли получающие авто-отчёты в 18:00
REPORT_ROLES = {"manager"}

# Роли с полным доступом
ADMIN_ROLES = {"manager"}

ROLE_NAMES = {
    "manager":      "👔 Директор по производству",
    "project_lead": "📋 Руководитель проекта",
    "shop_chief":   "🏭 Начальник цеха",
    "brigade_cut":  "✂️ Бригадир резки",
    "brigade_kiln": "🔥 Бригадир печи закалки",
    "mechanic":     "🔧 Механик/Слесарь-наладчик",
}

# Утренние задачи по ролям
MORNING_TASKS = {
    "mechanic": [
        "🔧 Проверить уровень масла в компрессоре",
        "🔧 Смазать подшипники и направляющие (по графику ТО)",
        "🔩 Проверить натяжение ремней и цепей",
        "👁 Визуальный осмотр всего оборудования — утечки, трещины, посторонние предметы",
        "🔴 Протестировать кнопки АВАРИЙНОГО СТОПА на каждой машине",
        "🧹 Убрать стеклянную крошку с конвейерных зон",
        "⚡ Проверить заземление электрооборудования",
    ],
    "brigade_cut": [
        "⭕ Проверить алмазные диски Bottero — нет сколов, износ ≤30%",
        "🧹 Очистить зону реза от стеклянного мусора и пыли",
        "💧 Проверить охлаждение Hantech XC3MA — уровень воды, фильтры",
        "🔩 Проверить прижимные ролики и направляющие",
        "⚙️ Запустить холостой прогон Bottero — нет посторонних шумов",
    ],
    "brigade_kiln": [
        "🌡 Проверить температуру печи NorthGlass — по технологической карте",
        "🔴 КРИТИЧНО: Отклонение температуры → не загружать стекло!",
        "💨 Проверить давление воздуха в секции закалки",
        "🧹 Очистить ролики от стеклянной крошки",
        "🔥 Запустить холостой прогон если был перерыв >4 часов",
    ],
    "shop_chief": [
        "📋 Проверить статус смен — все ли операторы на месте",
        "📊 Просмотреть вчерашний отчёт",
        "🔍 Обойти производство — визуальный контроль",
        "📝 Убедиться что план на день доведён до бригадиров",
    ],
    "project_lead": [
        "📊 Просмотреть вчерашний отчёт",
        "📋 Проверить статус выполнения задач",
        "🔍 Контроль ключевых показателей производства",
    ],
    "manager": [
        "📊 Просмотреть ежедневный отчёт",
        "👥 Проверить статус сотрудников",
        "📋 Контроль производственных показателей",
    ],
}

# Состояния разговора
(
    AUTH_PHONE,
    MAIN_MENU,
    SELECT_EQUIPMENT,
    CHECKLIST,
    PROBLEM_DESCRIPTION,
    AI_DIALOG,
    DIAGNOSTIC_MODE,
) = range(7)

# ─── Хранилище сессий ────────────────────────────────────────────────────────
sessions = {}   # {user_id: session_data}
daily_report = []  # накапливаем за день
AUTH_FILE = "auth_users.json"

def load_auth_users():
    """Загружает сохранённых пользователей из файла"""
    import os
    if os.path.exists(AUTH_FILE):
        try:
            with open(AUTH_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {}

def save_auth_users(auth_data):
    """Сохраняет пользователей в файл"""
    try:
        with open(AUTH_FILE, "w", encoding="utf-8") as f:
            json.dump(auth_data, f, ensure_ascii=False, indent=2)
    except Exception as e:
        logger.error(f"Ошибка сохранения auth: {e}")

# Загружаем сохранённых пользователей при старте
AUTH_USERS_SAVED = load_auth_users()

def get_session(user_id):
    uid = str(user_id)
    if uid not in sessions:
        # Проверяем сохранённую авторизацию
        if uid in AUTH_USERS_SAVED:
            saved = AUTH_USERS_SAVED[uid]
            sessions[uid] = {
                "phone": saved.get("phone"),
                "name": saved.get("name"),
                "role": saved.get("role"),
                "language": saved.get("language", "ru"),
                "current_equipment": None,
                "checklist_step": 0,
                "session_start": datetime.now(),
                "current_problem_start": None,
                "ai_history": [],
                "completed_steps": [],
                "problems": [],
            }
        else:
            sessions[uid] = {
                "phone": None,
                "name": None,
                "role": None,
                "language": "ru",
                "current_equipment": None,
                "checklist_step": 0,
                "session_start": None,
                "current_problem_start": None,
                "ai_history": [],
                "completed_steps": [],
                "problems": [],
            }
    return sessions[uid]


def save_to_report(session, equipment_name, problem_text, resolved, downtime_minutes=None):
    # Берем компанию из текущей сессии пользователя
    user_company = session.get("company", "unknown")
    
    daily_report.append({
        "company": user_company, # <--- ЭТО САМОЕ ВАЖНОЕ
        "timestamp": datetime.now().strftime("%d.%m.%Y %H:%M"),
        "employee": session.get("name", "—"),
        "equipment": equipment_name,
        "problem": problem_text,
        "resolved": resolved,
        "downtime": downtime_minutes,
    })

def get_duration(start_time):
    if not start_time:
        return "—"
    diff = datetime.now() - start_time
    mins = int(diff.total_seconds() / 60)
    return f"{mins} мин"


# ─── Тексты ──────────────────────────────────────────────────────────────────
def txt(lang, key, **kwargs):
    texts = {
        "ru": {
            "welcome": "👋 Добро пожаловать в *Zertex.ai*!\nАI-помощник для промышленного предприятия\n\nДля авторизации отправьте ваш номер телефона:",
            "share_phone": "📱 Поделиться номером телефона",
            "auth_ok": "✅ Авторизация успешна!\nДобро пожаловать, *{name}*!",
            "auth_fail": "❌ Ваш номер не найден в системе.\nОбратитесь к руководителю.",
            "main_menu": "🏭 *Главное меню*\nВыберите действие:",
            "btn_checklist": "✅ Начать проверку оборудования",
            "btn_history": "📊 История сессий",
            "btn_help": "ℹ️ Помощь",
            "select_equipment": "🔧 *Выберите оборудование:*",
            "checklist_start": "📋 *Проверка: {equipment}*\nШаг {step} из {total}:\n\n{text}",
            "btn_done": "✅ Выполнено",
            "btn_ask_ai": "🤖 Спросить ИИ",
            "btn_problem": "⚠️ Есть проблема",
            "btn_next_equip": "➡️ Следующее оборудование",
            "btn_finish": "🏁 Завершить",
            "step_done": "✅ Шаг {step} выполнен!",
            "all_done": "🎉 *Проверка завершена!*\nВсе {total} шагов выполнены.\n\nПерейти к следующему оборудованию?",
            "problem_prompt": "⚠️ *Режим диагностики*\n\nОпишите проблему подробно:\n- Что происходит?\n- Когда началось?\n- Какие признаки?",
            "ai_thinking": "🔄 ИИ анализирует...",
            "btn_resolved": "✅ Проблема решена",
            "btn_not_resolved": "❌ Не решена",
            "btn_disconnect": "🔌 Отключить оборудование",
            "btn_call_service": "📞 Связаться с сервисом",
            "resolved_ok": "✅ Отлично! Проблема устранена.\nВремя простоя: *{time}*",
            "escalate": "🚨 Зафиксировано. Руководитель уведомлён.\nРекомендуется:\n1. Отключить оборудование\n2. Связаться с сервисной службой производителя",
            "ask_ai_prompt": "🤖 Задайте ваш вопрос по текущему оборудованию:",
            "manager_menu": "👔 *Панель руководителя*\n\nВыберите действие:",
            "btn_report_now": "📊 Отчёт сейчас",
            "btn_live_status": "🔴 Текущий статус",
        },
        "kz": {
            "welcome": "👋 *Zertex.ai*-ға қош келдіңіз!\nПромышленное предприятие үшін ЖИ-көмекші\n\nАвторизация үшін телефон нөміріңізді жіберіңіз:",
            "share_phone": "📱 Телефон нөмірімен бөлісу",
            "auth_ok": "✅ Авторизация сәтті!\nҚош келдіңіз, *{name}*!",
            "auth_fail": "❌ Нөміріңіз жүйеде табылмады.\nБасшыға хабарласыңыз.",
            "main_menu": "🏭 *Басты мәзір*\nӘрекетті таңдаңыз:",
            "btn_checklist": "✅ Жабдықты тексеруді бастау",
            "select_equipment": "🔧 *Жабдықты таңдаңыз:*",
            "btn_done": "✅ Орындалды",
            "btn_ask_ai": "🤖 ЖИ-дан сұрау",
            "btn_problem": "⚠️ Мәселе бар",
            "problem_prompt": "⚠️ *Диагностика режимі*\n\nМәселені толық сипаттаңыз:\n- Не болып жатыр?\n- Қашан басталды?\n- Қандай белгілер бар?",
            "ai_thinking": "🔄 ЖИ талдап жатыр...",
            "btn_resolved": "✅ Мәселе шешілді",
            "btn_not_resolved": "❌ Шешілмеді",
        }
    }
    t = texts.get(lang, texts["ru"])
    result = t.get(key, texts["ru"].get(key, key))
    if kwargs:
        result = result.format(**kwargs)
    return result


# ─── Поиск по базе знаний (без ИИ) ──────────────────────────────────────────

async def ask_ai(user_message: str, history: list, equipment_name: str, equipment_id: str = None) -> str:
    """PromBilimDala API (localhost:8000)"""
    import httpx

    # Только эти ID имеют полную документацию в бэкенде
    KNOWN_IDS = {"1", "9", "10", "11", "12", "13", "14", "15", "16"}

    if equipment_id and equipment_id not in KNOWN_IDS:
        # Нет документации — вставляем название в сообщение, Claude ответит из общих знаний
        user_message = f"[Оборудование: {equipment_name}] {user_message}"
        equipment_id = None

    try:
        payload = {"message": user_message}
        if equipment_id:
            payload["equipment_id"] = equipment_id
        async with httpx.AsyncClient(timeout=30) as http_client:
            resp = await http_client.post("http://localhost:8000/api/chat/", json=payload)
            if resp.status_code == 200:
                return resp.json().get("answer", "Нет ответа.")
            raise Exception(f"API {resp.status_code}")
    except Exception as e:
        logger.error(f"API error: {e}")
        return "⚠️ ИИ временно недоступен. Обратитесь к мастеру или руководителю."


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    session = get_session(update.effective_user.id)
    if session.get("phone"):
        # Уже авторизован — сразу в меню
        name = session.get("name", "")
        role = session.get("role", "mechanic")
        role_name = ROLE_NAMES.get(role, "")
        tasks = MORNING_TASKS.get(role, [])
        task_text = ""
        if tasks:
            task_text = "\n\n*Задачи на начало смены:*\n" + "\n".join(tasks)
        await update.message.reply_text(
            f"👋 Добро пожаловать, *{name}*!\n{role_name}{task_text}",
            parse_mode="Markdown",
            reply_markup=ReplyKeyboardRemove()
        )
        return await show_main_menu(update, context)

    keyboard = [[KeyboardButton(txt("ru", "share_phone"), request_contact=True)]]
    await update.message.reply_text(
        txt("ru", "welcome"),
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardMarkup(keyboard, one_time_keyboard=True, resize_keyboard=True),
    )
    return AUTH_PHONE


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    phone = contact.phone_number
    if not phone.startswith("+"):
        phone = "+" + phone

    session = get_session(update.effective_user.id)

    # Нормализуем номер
    phone_clean = phone.replace(" ", "").replace("-", "")

    user_data = AUTHORIZED_USERS.get(phone_clean)
    if not user_data:
        await update.message.reply_text(txt("ru", "auth_fail"), reply_markup=ReplyKeyboardRemove())
        return AUTH_PHONE

    session["phone"] = phone_clean
    session["name"] = user_data["name"]
    session["role"] = user_data["role"]
    session["company"] = user_data.get("company", "default")
    session["session_start"] = datetime.now()

    # Сохраняем авторизацию навсегда
    uid = str(update.effective_user.id)
    AUTH_USERS_SAVED[uid] = {
        "phone": phone_clean,
        "name": user_data["name"],
        "role": user_data["role"],
        "company": user_data.get("company", "default"),
        "language": session.get("language", "ru"),
    }
    save_auth_users(AUTH_USERS_SAVED)

    await update.message.reply_text(
        txt("ru", "auth_ok", name=user_data["name"]),
        parse_mode="Markdown",
        reply_markup=ReplyKeyboardRemove(),
    )
    return await show_main_menu(update, context)


# Для бригадиров показываем только их оборудование, для остальных — всё доступное


async def show_my_equipment(update, context):
    """Показывает только своё оборудование для бригадиров"""
    query = update.callback_query
    await query.answer()
    session = get_session(update.effective_user.id)
    phone = session.get("phone", "")
    user_info = AUTHORIZED_USERS.get(phone, {})
    allowed = user_info.get("equipment")
    role_name = ROLE_NAMES.get(session.get("role",""), "")
    lines = [role_name + " - Moyo oborudovanie", ""]
    buttons = []
    for eq_id, eq in EQUIPMENT_LIST.items():
        if allowed is None or eq_id in allowed:
            lines.append("- " + eq["name"])
            buttons.append([InlineKeyboardButton(
                eq["short"], callback_data="equip_" + eq_id
            )])
    buttons.append([InlineKeyboardButton("Nazad", callback_data="back_main")])
    text = "\n".join(lines)
    await query.edit_message_text(text, reply_markup=InlineKeyboardMarkup(buttons))
    return SELECT_EQUIPMENT






def get_equipment_description(eq_id: str) -> str:
    eq = EQUIPMENT_LIST.get(eq_id)
    if not eq:
        return "Описание не найдено."
    desc = eq.get("description", "Описание не найдено.")
    if len(desc) > 3800:
        desc = desc[:3800] + "\n\n...(описание сокращено)"
    return desc


async def show_equipment_info(update, context):
    query = update.callback_query
    await query.answer()

    buttons = []
    for eq_id, eq in EQUIPMENT_LIST.items():
        mark = "📋" if eq.get("has_full_docs") else "📄"
        buttons.append([InlineKeyboardButton(
            f"{mark} {eq['name']}", callback_data=f"eq_info_{eq_id}"
        )])
    buttons.append([InlineKeyboardButton("◀️ Главное меню", callback_data="back_main")])

    await query.edit_message_text(
        "🏭 *Список оборудования*\n\nВыберите аппарат для просмотра описания:",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons),
    )
    return MAIN_MENU


async def show_equipment_detail(update, context):
    query = update.callback_query
    await query.answer()

    eq_id = query.data.replace("eq_info_", "")
    eq = EQUIPMENT_LIST.get(eq_id)
    if not eq:
        await query.answer("Оборудование не найдено", show_alert=True)
        return MAIN_MENU

    desc = get_equipment_description(eq_id)
    text = f"🔧 *{eq['name']}*\n\n{desc}"

    await query.edit_message_text(
        text,
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("◀️ Назад к списку", callback_data="equipment_list")],
            [InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
        ]),
    )
    return MAIN_MENU


async def show_users_list(update, context):
    query = update.callback_query
    await query.answer()
    
    # 1. Определяем, кто нажал на кнопку
    user_id = str(update.effective_user.id)
    # Достаем компанию текущего пользователя (вас)
    current_user_info = AUTH_USERS_SAVED.get(user_id, {})
    current_user_company = current_user_info.get("company", "default")
    
    lines = [f"📋 Сотрудники: {current_user_company}", ""]
    
    # 2. Перебираем сотрудников и фильтруем по компании
    for phone, info in AUTHORIZED_USERS.items():
        # ЕСЛИ компания сотрудника не совпадает с вашей — ПРОПУСКАЕМ
        if info.get("company") != current_user_company:
            continue
            
        role_name = ROLE_NAMES.get(info.get("role", ""), info.get("role", ""))
        registered = any(u.get("phone") == phone for u in AUTH_USERS_SAVED.values())
        
        eq = info.get("equipment")
        eq_str = ""
        if eq:
            eq_names = [EQUIPMENT_LIST.get(e, {}).get("short", e) for e in eq]
            eq_str = " [" + ", ".join(eq_names) + "]"
        
        icon = "✅" if registered else "⏳" # Сделал иконки чуть нагляднее
        lines.append(f"{icon} {info['name']} - {role_name}{eq_str}")
    
    lines.append("")
    lines.append("✅ = зарегистрирован  ⏳ = еще не входил")
    
    text = "\n".join(lines)
    
    bot_info = await context.bot.get_me()
    bot_link = f"https://t.me/{bot_info.username}"
    
    await query.edit_message_text(
        text,
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔗 Ссылка для сотрудников", url=bot_link)],
            [InlineKeyboardButton("⬅️ Главное меню", callback_data="back_main")],
        ])
    )
    return MAIN_MENU


async def show_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    session = get_session(update.effective_user.id)
    lang = session.get("language", "ru")
    role = session.get("role", "mechanic")

    if role in ("manager", "project_lead", "shop_chief"):
        keyboard = [
            [InlineKeyboardButton("✅ Проверка оборудования",        callback_data="start_checklist")],
            [InlineKeyboardButton("🏭 Список оборудования",          callback_data="equipment_list")],
            [InlineKeyboardButton("🧠 Диагностика неисправности",    callback_data="open_diag")],
            [InlineKeyboardButton("📊 Отчёт за сегодня",            callback_data="report_today")],
            [InlineKeyboardButton("🔴 Статус сотрудников",           callback_data="live_status")],
            [InlineKeyboardButton("👥 Управление сотрудниками",      callback_data="users_list")],
            [InlineKeyboardButton("📚 Обучение персонала",           callback_data="open_training")],
            [InlineKeyboardButton("🌐 Сменить язык / Тілді өзгерту", callback_data="change_lang")],
        ]
    elif role in ("brigade_cut", "brigade_kiln"):
        keyboard = [
            [InlineKeyboardButton("✅ Проверка оборудования",        callback_data="start_checklist")],
            [InlineKeyboardButton("🏭 Моё оборудование",             callback_data="my_equipment")],
            [InlineKeyboardButton("🧠 Диагностика неисправности",    callback_data="open_diag")],
            [InlineKeyboardButton("📚 Моё обучение",                 callback_data="open_training")],
            [InlineKeyboardButton("🌐 Сменить язык / Тілді өзгерту", callback_data="change_lang")],
        ]
    else:
        keyboard = [
            [InlineKeyboardButton("✅ Проверка оборудования",        callback_data="start_checklist")],
            [InlineKeyboardButton("🏭 Список оборудования",          callback_data="equipment_list")],
            [InlineKeyboardButton("🧠 Диагностика неисправности",    callback_data="open_diag")],
            [InlineKeyboardButton("📚 Моё обучение",                 callback_data="open_training")],
            [InlineKeyboardButton("🌐 Сменить язык / Тілді өзгерту", callback_data="change_lang")],
        ]

    msg = txt(lang, "main_menu")
    if update.callback_query:
        await update.callback_query.edit_message_text(msg, parse_mode="Markdown",
                                                       reply_markup=InlineKeyboardMarkup(keyboard))
    else:
        await update.message.reply_text(msg, parse_mode="Markdown",
                                        reply_markup=InlineKeyboardMarkup(keyboard))
    return MAIN_MENU


async def handle_main_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    session = get_session(update.effective_user.id)

    if query.data == "start_checklist":
        return await show_equipment_list(update, context)
    elif query.data == "equipment_list":
        return await show_equipment_info(update, context)
    elif query.data.startswith("eq_info_"):
        return await show_equipment_detail(update, context)
    elif query.data == "my_equipment":
        return await show_my_equipment(update, context)
    elif query.data == "open_training":
        return await show_training_menu(update, context)
    elif query.data == "train_staff_progress":
        return await show_staff_training_progress(update, context)
    elif query.data.startswith("train_module_"):
        return await show_module_menu(update, context)
    elif query.data.startswith("train_theory_"):
        return await show_theory_lesson(update, context)
    elif query.data.startswith("train_test_"):
        return await show_test_question(update, context)
    elif query.data.startswith("train_answer_"):
        return await handle_test_answer(update, context)
    elif query.data == "open_diag":
        session["ai_mode"] = "problem"
        session["current_problem_start"] = datetime.now()
        session["ai_history"] = []
        session["current_equipment"] = None
        buttons = []
        for eq_id, eq in EQUIPMENT_LIST.items():
            buttons.append([InlineKeyboardButton(f"🔧 {eq['short']}", callback_data=f"diag_equip_{eq_id}")])
        buttons.append([InlineKeyboardButton("⬅️ Назад", callback_data="back_main")])
        await query.edit_message_text(
            "🧠 *Диагностика неисправности*\n\nВыберите оборудование:",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(buttons),
        )
        return SELECT_EQUIPMENT
    elif query.data == "users_list":
        return await show_users_list(update, context)
    elif query.data == "change_lang":
        session["language"] = "kz" if session.get("language") == "ru" else "ru"
        # Сохраняем язык
        uid = str(update.effective_user.id)
        if uid in AUTH_USERS_SAVED:
            AUTH_USERS_SAVED[uid]["language"] = session["language"]
            save_auth_users(AUTH_USERS_SAVED)
        await query.edit_message_text(
            "✅ Язык изменён / Тіл өзгертілді",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ Назад / Артқа", callback_data="back_main")
            ]])
        )
        return MAIN_MENU
    elif query.data == "back_main":
        return await show_main_menu(update, context)
    elif query.data == "report_today":
        return await send_report_to_chat(update, context)
    elif query.data == "live_status":
        return await show_live_status(update, context)


async def show_equipment_list(update: Update, context: ContextTypes.DEFAULT_TYPE):
    session = get_session(update.effective_user.id)
    lang = session.get("language", "ru")

    buttons = []
    for eq_id, eq in EQUIPMENT_LIST.items():
        name = eq["name_kz"] if lang == "kz" else eq["name"]
        buttons.append([InlineKeyboardButton(f"🔧 {eq['short']}", callback_data=f"equip_{eq_id}")])
    buttons.append([InlineKeyboardButton("◀️ Назад", callback_data="back_main")])

    await update.callback_query.edit_message_text(
        txt(lang, "select_equipment"),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(buttons),
    )
    return SELECT_EQUIPMENT


async def handle_equipment_select(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if query.data == "back_main":
        return await show_main_menu(update, context)

    # Диагностика из главного меню
    if query.data.startswith("diag_equip_"):
        eq_id = query.data.replace("diag_equip_", "")
        session = get_session(update.effective_user.id)
        session["current_equipment"] = eq_id
        await query.edit_message_text(
            txt(session.get("language", "ru"), "problem_prompt"),
            parse_mode="Markdown",
        )
        return PROBLEM_DESCRIPTION

    eq_id = query.data.replace("equip_", "")
    session = get_session(update.effective_user.id)
    session["current_equipment"] = eq_id
    session["checklist_step"] = 0
    session["completed_steps"] = []
    session["session_start"] = datetime.now()

    return await show_checklist_step(update, context)


async def show_checklist_step(update: Update, context: ContextTypes.DEFAULT_TYPE):
    session = get_session(update.effective_user.id)
    lang = session.get("language", "ru")
    eq_id = session["current_equipment"]
    eq = EQUIPMENT_LIST[eq_id]
    step_idx = session["checklist_step"]

    checklist = eq.get("checklist", [])

    if step_idx >= len(checklist):
        # Все шаги выполнены
        keyboard = [
            [InlineKeyboardButton("➡️ Следующее оборудование", callback_data="next_equipment")],
            [InlineKeyboardButton("🏁 Завершить сессию", callback_data="finish_session")],
        ]
        eq_name = eq["name_kz"] if lang == "kz" else eq["name"]
        await update.callback_query.edit_message_text(
            f"🎉 *Проверка завершена!*\nОборудование: *{eq_name}*\nВсе {len(checklist)} шагов выполнены ✅",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        return CHECKLIST

    step = checklist[step_idx]
    step_text = step.get("step_kz" if lang == "kz" else "step", step["step"])
    eq_name = eq["name_kz"] if lang == "kz" else eq["name"]

    critical_mark = "🔴 " if step.get("critical") else ""
    text = (
        f"📋 *{eq_name}*\n"
        f"Шаг {step_idx + 1} из {len(checklist)}\n\n"
        f"{critical_mark}{step_text}"
    )

    keyboard = [
        [InlineKeyboardButton(txt(lang, "btn_done"), callback_data="step_done")],
        [InlineKeyboardButton(txt(lang, "btn_ask_ai"), callback_data="step_ask_ai")],
        [InlineKeyboardButton(txt(lang, "btn_problem"), callback_data="step_problem")],
    ]

    if update.callback_query:
        await update.callback_query.edit_message_text(
            text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )
    else:
        await update.message.reply_text(
            text, parse_mode="Markdown", reply_markup=InlineKeyboardMarkup(keyboard)
        )
    return CHECKLIST


async def handle_checklist(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    session = get_session(update.effective_user.id)

    if query.data == "step_done":
        session["checklist_step"] += 1
        return await show_checklist_step(update, context)

    elif query.data == "step_ask_ai":
        session["ai_mode"] = "question"
        session["ai_history"] = []
        await query.edit_message_text(
            txt(session.get("language", "ru"), "ask_ai_prompt"),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ Назад", callback_data="back_checklist")
            ]])
        )
        return AI_DIALOG

    elif query.data == "step_problem":
        session["ai_mode"] = "problem"
        session["current_problem_start"] = datetime.now()
        session["ai_history"] = []
        await query.edit_message_text(
            txt(session.get("language", "ru"), "problem_prompt"),
            parse_mode="Markdown",
        )
        return PROBLEM_DESCRIPTION

    elif query.data == "next_equipment":
        return await show_equipment_list(update, context)

    elif query.data == "finish_session":
        return await finish_session(update, context)

    elif query.data == "back_checklist":
        return await show_checklist_step(update, context)


async def handle_problem_description(update: Update, context: ContextTypes.DEFAULT_TYPE):
    session = get_session(update.effective_user.id)
    lang = session.get("language", "ru")
    eq_id = session.get("current_equipment", "1")
    eq_name = EQUIPMENT_LIST[eq_id]["name"]

    problem_text = update.message.text
    session["current_problem_text"] = problem_text

    # Показываем индикатор "думает"
    thinking_msg = await update.message.reply_text(txt(lang, "ai_thinking"))

    # Получаем ответ от ИИ
    ai_response = await ask_ai(problem_text, [], eq_name, equipment_id=eq_id)
    session["ai_history"] = [
        {"role": "user", "content": problem_text},
        {"role": "assistant", "content": ai_response},
    ]

    await thinking_msg.delete()

    keyboard = [
        [InlineKeyboardButton(txt(lang, "btn_resolved"), callback_data="problem_resolved")],
        [InlineKeyboardButton(txt(lang, "btn_not_resolved"), callback_data="problem_not_resolved")],
        [InlineKeyboardButton("💬 Уточнить / задать вопрос", callback_data="problem_clarify")],
    ]

    await update.message.reply_text(
        f"🤖 *ИИ-диагностика:*\n\n{ai_response}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )
    return DIAGNOSTIC_MODE


async def handle_ai_dialog(update: Update, context: ContextTypes.DEFAULT_TYPE):
    session = get_session(update.effective_user.id)
    lang = session.get("language", "ru")
    eq_id = session.get("current_equipment", "1")
    eq_name = EQUIPMENT_LIST[eq_id]["name"]

    if update.callback_query:
        if update.callback_query.data == "back_checklist":
            await update.callback_query.answer()
            return await show_checklist_step(update, context)
        return AI_DIALOG

    user_text = update.message.text
    thinking_msg = await update.message.reply_text(txt(lang, "ai_thinking"))

    history = session.get("ai_history", [])
    ai_response = await ask_ai(user_text, history, eq_name, equipment_id=eq_id)

    session["ai_history"].append({"role": "user", "content": user_text})
    session["ai_history"].append({"role": "assistant", "content": ai_response})

    await thinking_msg.delete()

    keyboard = [[InlineKeyboardButton("◀️ Назад к чек-листу", callback_data="back_checklist")]]
    await update.message.reply_text(
        f"🤖 {ai_response}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )
    return AI_DIALOG


async def handle_diagnostic(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    session = get_session(update.effective_user.id)
    lang = session.get("language", "ru")
    eq_id = session.get("current_equipment", "1")
    eq_name = EQUIPMENT_LIST[eq_id]["name"]

    if query.data == "problem_resolved":
        downtime = None
        if session.get("current_problem_start"):
            diff = datetime.now() - session["current_problem_start"]
            downtime = int(diff.total_seconds() / 60)

        problem_text = session.get("current_problem_text", "—")
        session.setdefault("problems", []).append({
            "text": problem_text,
            "resolved": True,
            "downtime": downtime,
        })
        save_to_report(session, eq_name, problem_text, True, downtime)

        downtime_str = f"{downtime} мин" if downtime is not None else "—"
        await query.edit_message_text(
            txt(lang, "resolved_ok", time=downtime_str),
            parse_mode="Markdown",
        )
        # Уведомить руководителя
        await notify_manager(context, session, eq_name, problem_text, True, downtime)
        # Вернуться к чек-листу
        session["checklist_step"] += 1
        return await show_checklist_step(update, context)

    elif query.data == "problem_not_resolved":
        keyboard = [
            [InlineKeyboardButton(txt(lang, "btn_disconnect"), callback_data="escalate_disconnect")],
            [InlineKeyboardButton(txt(lang, "btn_call_service"), callback_data="escalate_service")],
        ]
        await query.edit_message_text(
            txt(lang, "escalate"),
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
        problem_text = session.get("current_problem_text", "—")
        save_to_report(session, eq_name, problem_text, False)
        await notify_manager(context, session, eq_name, problem_text, False, None)
        return DIAGNOSTIC_MODE

    elif query.data == "problem_clarify":
        await query.edit_message_text(
            "💬 Задайте уточняющий вопрос:",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("◀️ Назад", callback_data="back_checklist")
            ]])
        )
        return AI_DIALOG

    elif query.data in ("escalate_disconnect", "escalate_service"):
        action = "Оборудование отключено" if query.data == "escalate_disconnect" else "Вызвана сервисная служба"
        await query.edit_message_text(
            f"✅ {action}. Руководитель уведомлён.",
            parse_mode="Markdown",
        )
        return await show_main_menu(update, context)

    elif query.data == "back_checklist":
        return await show_checklist_step(update, context)


async def handle_clarify_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает текстовое уточнение в режиме диагностики"""
    return await handle_ai_dialog(update, context)


async def transcribe_voice(file_bytes: bytes, file_name: str = "audio.ogg") -> str:
    """Распознаёт голосовое через OpenAI Whisper"""
    if not OPENAI_API_KEY:
        return ""
    try:
        import httpx
        async with httpx.AsyncClient(timeout=30) as client_http:
            response = await client_http.post(
                "https://api.openai.com/v1/audio/transcriptions",
                headers={"Authorization": f"Bearer {OPENAI_API_KEY}"},
                files={"file": (file_name, file_bytes, "audio/ogg")},
                data={"model": "whisper-1", "language": "ru"},
            )
            if response.status_code == 200:
                return response.json().get("text", "")
            return ""
    except Exception as e:
        logger.error(f"Whisper error: {e}")
        return ""


async def analyze_image_with_claude(image_bytes: bytes, mime_type: str,
                                    equipment_name: str, caption: str = "") -> str:
    """Анализирует фото через Claude Vision"""
    import base64
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
    image_b64 = base64.standard_b64encode(image_bytes).decode("utf-8")
    eq_lower = equipment_name.lower()

    if any(x in equipment_name for x in ["NorthGlass", "Northglass"]) or any(x in eq_lower for x in ["закал", "печ"]):
        knowledge = EQUIPMENT_LIST["1"].get("problems", "")
    elif any(x in equipment_name for x in ["Bottero", "363 BCS"]) or "bottero" in eq_lower:
        knowledge = EQUIPMENT_LIST["2"].get("description", "") + "\n\n" + EQUIPMENT_LIST["2"].get("problems", "")
    else:
        knowledge = f"Оборудование: {equipment_name}. Стекольное производство ТОО EuroGlass."

    user_text = caption if caption else "Проанализируй изображение. Определи дефекты, неисправности или отклонения от нормы."
    system = (
        f"Ты — ИИ-помощник ZertexAI для компаний. "
        f"Анализируй изображения с оборудования и стекла. "
        f"База знаний:\n{knowledge}\n\n"
        f"Дай конкретный анализ на русском языке: что видишь, есть ли дефекты, что делать."
    )
    try:
        response = client.messages.create(
            model="claude-sonnet-4-6",
            max_tokens=1000,
            system=system,
            messages=[{"role": "user", "content": [
                {"type": "image", "source": {"type": "base64", "media_type": mime_type, "data": image_b64}},
                {"type": "text", "text": user_text},
            ]}],
        )
        return response.content[0].text
    except Exception as e:
        logger.error(f"Vision error: {e}")
        return "⚠️ Не удалось проанализировать изображение. Попробуйте ещё раз."


async def extract_text_from_file(file_bytes: bytes, file_name: str) -> str:
    """Извлекает текст из PDF, DOCX, TXT"""
    import io
    name_lower = file_name.lower()
    try:
        if name_lower.endswith(".pdf"):
            import pdfplumber
            with pdfplumber.open(io.BytesIO(file_bytes)) as pdf:
                pages = []
                for page in pdf.pages[:15]:
                    t = page.extract_text()
                    if t:
                        pages.append(t)
            return "\n\n".join(pages)
        elif name_lower.endswith(".docx"):
            from docx import Document
            doc = Document(io.BytesIO(file_bytes))
            return "\n".join(p.text for p in doc.paragraphs if p.text.strip())
        elif name_lower.endswith((".txt", ".csv", ".log", ".md")):
            return file_bytes.decode("utf-8", errors="replace")
        else:
            return file_bytes.decode("utf-8", errors="replace")[:6000]
    except Exception as e:
        logger.error(f"Text extract error: {e}")
        return ""


async def handle_voice_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает голосовые сообщения"""
    session = get_session(update.effective_user.id)
    if not session.get("phone"):
        await update.message.reply_text("❌ Сначала авторизуйтесь через /start")
        return

    voice = update.message.voice or update.message.audio
    if not voice:
        return

    thinking = await update.message.reply_text("🎙️ Распознаю голос...")
    try:
        file = await context.bot.get_file(voice.file_id)
        file_bytes = await file.download_as_bytearray()
        transcribed = await transcribe_voice(bytes(file_bytes))

        if not transcribed:
            await thinking.edit_text("⚠️ Не удалось распознать голос. Напишите текстом.")
            return

        await thinking.edit_text(f"🎙️ *Распознан текст:*\n_{transcribed}_", parse_mode="Markdown")

        eq_id = session.get("current_equipment", "1")
        if eq_id not in EQUIPMENT_LIST:
            eq_id = "1"
        eq_name = EQUIPMENT_LIST[eq_id]["name"]

        thinking2 = await update.message.reply_text("🔄 ИИ анализирует...")
        history = session.get("ai_history", [])
        ai_response = await ask_ai(transcribed, history, eq_name, equipment_id=eq_id)

        session.setdefault("ai_history", [])
        session["ai_history"].append({"role": "user", "content": transcribed})
        session["ai_history"].append({"role": "assistant", "content": ai_response})
        await thinking2.delete()

        keyboard = [
            [InlineKeyboardButton("◀️ Назад к чек-листу", callback_data="back_checklist"),
             InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
        ]
        await update.message.reply_text(
            f"🤖 *ИИ-ответ:*\n\n{ai_response}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
    except Exception as e:
        logger.error(f"Voice handler error: {e}")
        await thinking.edit_text("⚠️ Ошибка обработки голоса. Попробуйте ещё раз.")


async def handle_photo_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает фото"""
    session = get_session(update.effective_user.id)
    if not session.get("phone"):
        await update.message.reply_text("❌ Сначала авторизуйтесь через /start")
        return

    thinking = await update.message.reply_text("🖼️ Анализирую изображение...")
    try:
        photo = update.message.photo[-1]
        file = await context.bot.get_file(photo.file_id)
        file_bytes = await file.download_as_bytearray()

        caption = update.message.caption or ""
        eq_id = session.get("current_equipment", "1")
        if eq_id not in EQUIPMENT_LIST:
            eq_id = "1"
        eq_name = EQUIPMENT_LIST[eq_id]["name"]

        ai_response = await analyze_image_with_claude(bytes(file_bytes), "image/jpeg", eq_name, caption)

        session.setdefault("ai_history", [])
        session["ai_history"].append({"role": "user", "content": f"[Фото] {caption}"})
        session["ai_history"].append({"role": "assistant", "content": ai_response})
        await thinking.delete()

        keyboard = [
            [InlineKeyboardButton("💬 Уточнить вопрос", callback_data="problem_clarify")],
            [InlineKeyboardButton("⚠️ Зафиксировать проблему", callback_data="step_problem")],
            [InlineKeyboardButton("◀️ Назад к чек-листу", callback_data="back_checklist"),
             InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
        ]
        await update.message.reply_text(
            f"🤖 *Анализ изображения:*\n\n{ai_response}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
    except Exception as e:
        logger.error(f"Photo handler error: {e}")
        await thinking.edit_text("⚠️ Ошибка анализа фото. Попробуйте ещё раз.")


async def handle_document_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает документы (PDF, DOCX, TXT и изображения-файлы)"""
    session = get_session(update.effective_user.id)
    if not session.get("phone"):
        await update.message.reply_text("❌ Сначала авторизуйтесь через /start")
        return

    doc = update.message.document
    if not doc:
        return

    file_name = doc.file_name or "document"
    file_size_mb = (doc.file_size or 0) / (1024 * 1024)
    if file_size_mb > 20:
        await update.message.reply_text("⚠️ Файл слишком большой (>20 МБ).")
        return

    thinking = await update.message.reply_text(f"📄 Читаю файл *{file_name}*...", parse_mode="Markdown")
    try:
        file = await context.bot.get_file(doc.file_id)
        file_bytes = await file.download_as_bytearray()

        eq_id = session.get("current_equipment", "1")
        if eq_id not in EQUIPMENT_LIST:
            eq_id = "1"
        eq_name = EQUIPMENT_LIST[eq_id]["name"]

        name_lower = file_name.lower()
        is_image = any(name_lower.endswith(ext) for ext in [".jpg",".jpeg",".png",".webp",".gif",".bmp"])

        if is_image:
            ext_to_mime = {".jpg":"image/jpeg",".jpeg":"image/jpeg",".png":"image/png",".webp":"image/webp",".gif":"image/gif",".bmp":"image/png"}
            ext = "." + name_lower.rsplit(".", 1)[-1]
            mime_type = ext_to_mime.get(ext, "image/jpeg")
            caption = update.message.caption or ""
            ai_response = await analyze_image_with_claude(bytes(file_bytes), mime_type, eq_name, caption)
            prefix = "🤖 *Анализ изображения:*"
        else:
            text_content = await extract_text_from_file(bytes(file_bytes), file_name)
            if not text_content.strip():
                await thinking.edit_text(f"⚠️ Не удалось извлечь текст из *{file_name}*. Поддерживаются: PDF, DOCX, TXT.", parse_mode="Markdown")
                return
            await thinking.edit_text(f"📄 Извлечено {len(text_content)} символов. Анализирую...")

            client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)
            doc_text = text_content[:8000]
            system = (
                f"Ты — ИИ-помощник PromBilimDala для ТОО «EuroGlass».\n"
                f"Оборудование: {eq_name}.\n"
                f"Проанализируй документ, выдели ключевую информацию, проблемы, параметры. Отвечай на русском."
            )
            response = client.messages.create(
                model="claude-sonnet-4-6", max_tokens=1200, system=system,
                messages=[{"role":"user","content":f"Файл: {file_name}\n\n{doc_text}"}],
            )
            ai_response = response.content[0].text
            prefix = f"🤖 *Анализ документа ({file_name}):*"

        session.setdefault("ai_history", [])
        session["ai_history"].append({"role":"user","content":f"[Файл: {file_name}]"})
        session["ai_history"].append({"role":"assistant","content":ai_response})
        await thinking.delete()

        keyboard = [
            [InlineKeyboardButton("💬 Уточнить вопрос", callback_data="problem_clarify")],
            [InlineKeyboardButton("◀️ Назад к чек-листу", callback_data="back_checklist"),
             InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
        ]
        await update.message.reply_text(
            f"{prefix}\n\n{ai_response}",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(keyboard),
        )
    except Exception as e:
        logger.error(f"Document handler error: {e}")
        await thinking.edit_text("⚠️ Ошибка обработки файла. Попробуйте ещё раз.")


async def cmd_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /menu — вернуться в главное меню"""
    return await start(update, context)


async def cmd_help(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /help — краткая справка"""
    session = get_session(update.effective_user.id)
    if not session.get("phone"):
        await update.message.reply_text("Введите /start чтобы авторизоваться.")
        return
    text = (
        "📖 *PromBilimDala — справка*\n\n"
        "Команды:\n"
        "/start — главное меню\n"
        "/menu — вернуться в главное меню из любого места\n"
        "/help — эта справка\n\n"
        "Возможности:\n"
        "• Отправьте *фото* — ИИ проанализирует дефект на снимке\n"
        "• Отправьте *голосовое* — бот распознает и ответит\n"
        "• Отправьте *PDF или DOCX* — бот прочитает документ\n"
        "• Нажмите *Диагностика* — опишите проблему\n\n"
        "Если потерялись — нажмите /menu"
    )
    await update.message.reply_text(text, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")
        ]]))


async def handle_free_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Свободный вопрос ИИ из главного меню"""
    session = get_session(update.effective_user.id)
    if not session.get("phone"):
        await update.message.reply_text("❌ Сначала авторизуйтесь через /start")
        return MAIN_MENU

    lang = session.get("language", "ru")
    user_text = update.message.text

    thinking = await update.message.reply_text("🔄 ИИ анализирует...")
    history = session.get("ai_history", [])
    ai_response = await ask_ai(user_text, history, "")

    session.setdefault("ai_history", [])
    session["ai_history"].append({"role": "user", "content": user_text})
    session["ai_history"].append({"role": "assistant", "content": ai_response})
    await thinking.delete()

    await update.message.reply_text(
        f"🤖 {ai_response}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")
        ]]),
    )
    return MAIN_MENU




async def finish_session(update: Update, context: ContextTypes.DEFAULT_TYPE):
    session = get_session(update.effective_user.id)
    duration = get_duration(session.get("session_start"))
    problems_count = len(session.get("problems", []))
    resolved_count = sum(1 for p in session.get("problems", []) if p.get("resolved"))

    text = (
        f"🏁 *Сессия завершена*\n\n"
        f"👤 Сотрудник: {session.get('name', '—')}\n"
        f"⏱ Длительность: {duration}\n"
        f"⚠️ Проблем обнаружено: {problems_count}\n"
        f"✅ Решено: {resolved_count}\n\n"
        f"Хорошей работы! 💪"
    )

    if update.callback_query:
        await update.callback_query.edit_message_text(text, parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup([[
                InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")
            ]]))
    else:
        await update.message.reply_text(text, parse_mode="Markdown")

    # Сбросить сессионные данные (не авторизацию)
    session["checklist_step"] = 0
    session["problems"] = []
    session["current_equipment"] = None
    return MAIN_MENU


# ─── Уведомление руководителя (Алерты в реальном времени) ──────────────────────
async def notify_manager(context, session, equipment, problem, resolved, downtime):
    """Отправляет уведомление ТОЛЬКО руководителям ТОЙ ЖЕ компании, где работает сотрудник"""
    status = "✅ РЕШЕНА" if resolved else "❌ НЕ РЕШЕНА — ТРЕБУЕТ ВНИМАНИЯ"
    downtime_str = f"{downtime} мин" if downtime else "—"
    emp_name  = session.get("name", "—")
    emp_phone = session.get("phone", "—")
    
    # ВАЖНО: Берем компанию из текущей сессии сотрудника
    emp_company = session.get("company", "Zertex Digital Solutions")
    now_str   = datetime.now().strftime("%d.%m.%Y %H:%M")

    text = (
        f"🚨 *Уведомление Zertex.ai*\n"
        f"🏢 Компания: *{emp_company}*\n\n"
        f"👤 Сотрудник: {emp_name} ({emp_phone})\n"
        f"🔧 Оборудование: {equipment}\n"
        f"⚠️ Проблема: {problem}\n"
        f"📊 Статус: {status}\n"
        f"⏱ Время простоя: {downtime_str}\n"
        f"🕐 Время: {now_str}"
    )

    # Если проблема не решена, добавляем кнопки действий для руководителя
    keyboard = None
    if not resolved:
        keyboard = InlineKeyboardMarkup([[
            InlineKeyboardButton("✅ Принял", callback_data="mgr_ack_ok"),
            InlineKeyboardButton("📞 Связаться", callback_data=f"mgr_call_{emp_phone}"),
        ]])

    sent = 0
    # Фильтруем: отправляем только тем, кто manager И из той же компании
    for uid, info in AUTH_USERS_SAVED.items():
        if info.get("role") in REPORT_ROLES and info.get("company") == emp_company:
            try:
                await context.bot.send_message(
                    int(uid), text, parse_mode="Markdown", reply_markup=keyboard
                )
                sent += 1
            except Exception as e:
                logger.warning(f"Не удалось отправить алерт руководителю {uid}: {e}")

    logger.info(f"📢 Уведомление компании {emp_company} отправлено {sent} чел.")


# ─── Ежедневный вечерний отчёт (18:00) ─────────────────────────────────────────
async def send_daily_report(bot):
    """Формирует и рассылает раздельные отчёты для каждой компании"""
    now = datetime.now()
    date_str = now.strftime("%d.%m.%Y")
    
    # 1. Получаем список всех компаний, чьи сотрудники есть в системе
    companies = set(info.get("company") for info in AUTH_USERS_SAVED.values() if info.get("company"))

    if not companies:
        logger.warning("⚠️ Нет компаний для отправки отчёта.")
        return

    for company_id in companies:
        # 2. Фильтруем инциденты только для текущей компании из списка daily_report
        # (Убедись, что при записи в daily_report ты добавляешь поле 'company')
        company_incidents = [r for r in daily_report if r.get("company") == company_id]
        
        # Если за день не было инцидентов
        if not company_incidents:
            text = (
                f"📊 *Ежедневный отчёт Zertex.ai*\n"
                f"🏢 Компания: *{company_id}*\n"
                f"📅 Дата: {date_str}\n\n"
                f"✅ За смену инцидентов не зафиксировано. Все системы в норме."
            )
        else:
            total = len(company_incidents)
            resolved = sum(1 for r in company_incidents if r.get("resolved"))
            unresolved = total - resolved
            
            lines = [
                f"📊 *Ежедневный отчёт Zertex.ai*",
                f"🏢 Компания: *{company_id}*",
                f"📅 Дата: {date_str}",
                f"",
                f"📈 *Итоги смены:*",
                f"  • Всего событий: *{total}*",
                f"  • ✅ Исправлено: *{resolved}*",
                f"  • ❌ В работе: *{unresolved}*",
                f"",
                f"🔧 *Список происшествий:*",
            ]
            
            for i, r in enumerate(company_incidents, 1):
                status = "✅" if r.get("resolved") else "❌"
                lines.append(f"{i}. {r.get('equipment')} — {status} ({r.get('employee')})")
            
            text = "\n".join(lines)

        # 3. Отправляем отчёт только «своим» руководителям
        for uid, info in AUTH_USERS_SAVED.items():
            if info.get("role") in REPORT_ROLES and info.get("company") == company_id:
                try:
                    await bot.send_message(int(uid), text, parse_mode="Markdown")
                except Exception as e:
                    logger.error(f"Ошибка отчёта для {uid}: {e}")

    # 4. Очищаем список после рассылки всем компаниям
    daily_report.clear()
    logger.info("✅ Список daily_report очищен после рассылки по компаниям.")


async def send_morning_briefing(bot):
    """Утренняя рассылка задач каждому сотруднику в 8:00"""
    now_str = datetime.now().strftime("%d.%m.%Y")
    sent = 0

    # Перебираем всех, кто когда-либо авторизовался в боте
    for uid, info in AUTH_USERS_SAVED.items():
        role = info.get("role", "")
        name = info.get("name", "")
        # Вот здесь мы достаем компанию! 
        # Если ее нет (старый пользователь), будет написано "Zertex User"
        company_key = info.get("company", "default")
        user_company = COMPANY_NAMES.get(company_key, company_key) 
        role_key = info.get("role", "")
        role_display = ROLE_NAMES.get(role_key, "Сотрудник")

        # Задачи общие для ролей — это удобно, ничего фильтровать не надо
        tasks = MORNING_TASKS.get(role, [])
        if not tasks:
            continue

        role_name = ROLE_NAMES.get(role, "")
        task_lines = "\n".join(f"  {t}" for t in tasks)
        
        # В текст сообщения можно добавить название компании для солидности
        text = (
            f"☀️ *Доброе утро, {name}!*\n"
            f"*{user_company}*\n" 
            f"_{role_display}_\n"
            f"📅 {now_str}\n\n"
            f"📋 *Задачи на начало смены:*\n"
            f"{task_lines}\n\n"
            f"Нажмите /start чтобы начать проверку оборудования."
        )
        
        try:
            await bot.send_message(int(uid), text, parse_mode="Markdown")
            sent += 1
            logger.info(f"☀️ Утренняя рассылка → {name} ({user_company})")
        except Exception as e:
            logger.warning(f"Утренняя рассылка не доставлена {name} (id={uid}): {e}")

    if sent == 0:
        logger.warning("⚠️ Утренняя рассылка не доставлена никому!")
    else:
        logger.info(f"☀️ Утренняя рассылка отправлена {sent} сотрудникам")


async def send_report_to_chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    
    # Узнаем, кто запрашивает отчет и из какой он компании
    user_id = str(update.effective_user.id)
    user_info = AUTH_USERS_SAVED.get(user_id, {})
    user_company = user_info.get("company")

    # Фильтруем общие данные, оставляя только нужную компанию
    company_data = [r for r in daily_report if r.get("company") == user_company]

    if not company_data:
        text = f"📊 *Отчёт за {datetime.now().strftime('%d.%m.%Y')}*\n\nПроблем не зафиксировано ✅"
    else:
        lines = [f"📊 *Отчёт Zertex за {datetime.now().strftime('%d.%m.%Y')}*\n"]
        for i, r in enumerate(company_data, 1):
            status = "✅" if r["resolved"] else "❌"
            lines.append(f"{i}. {r['employee']} | {r['equipment']} | {status} | ⏱ {r.get('downtime', '—')} мин")
        text = "\n".join(lines)

    await query.edit_message_text(text, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("◀️ Назад", callback_data="back_main")
        ]]))
    return MAIN_MENU


async def show_live_status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    active = [s for s in sessions.values() if s.get("role") == "mechanic" and s.get("current_equipment")]
    if not active:
        text = "🟢 Все механики в режиме ожидания. Активных сессий нет."
    else:
        lines = ["🔴 *Активные сессии:*\n"]
        for s in active:
            eq_id = s.get("current_equipment")
            eq_name = EQUIPMENT_LIST.get(eq_id, {}).get("short", "—")
            lines.append(f"• {s.get('name', '—')} → {eq_name} | {get_duration(s.get('session_start'))}")
        text = "\n".join(lines)

    await query.edit_message_text(text, parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([[
            InlineKeyboardButton("◀️ Назад", callback_data="back_main")
        ]]))
    return MAIN_MENU


# ─── Запоминаем chat_id руководителя ─────────────────────────────────────────
async def post_auth_setup(user_id, context, phone):
    if phone == MANAGER_PHONE:
        context.bot_data["manager_chat_id"] = user_id



def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[
            CommandHandler("start", start),
            CommandHandler("menu",  cmd_menu),
            CommandHandler("help",  cmd_help),
        ],
        states={
            AUTH_PHONE: [
                MessageHandler(filters.CONTACT, handle_contact),
                MessageHandler(filters.TEXT & ~filters.COMMAND, start),
            ],
            MAIN_MENU: [
                CallbackQueryHandler(show_module_menu,         pattern="^train_module_"),
                CallbackQueryHandler(show_theory_lesson,       pattern="^train_theory_"),
                CallbackQueryHandler(show_test_question,       pattern="^train_test_"),
                CallbackQueryHandler(handle_test_answer,       pattern="^train_answer_"),
                CallbackQueryHandler(show_staff_training_progress, pattern="^train_staff_progress$"),
                CallbackQueryHandler(show_training_menu,       pattern="^open_training$"),
                CallbackQueryHandler(handle_main_menu),
                MessageHandler(filters.VOICE | filters.AUDIO,   handle_voice_message),
                MessageHandler(filters.PHOTO,                   handle_photo_message),
                MessageHandler(filters.Document.ALL,            handle_document_message),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_free_text),
            ],
            SELECT_EQUIPMENT: [
                CallbackQueryHandler(handle_equipment_select),
                MessageHandler(filters.VOICE | filters.AUDIO,   handle_voice_message),
                MessageHandler(filters.PHOTO,                   handle_photo_message),
                MessageHandler(filters.Document.ALL,            handle_document_message),
            ],
            CHECKLIST: [
                CallbackQueryHandler(handle_checklist),
                MessageHandler(filters.VOICE | filters.AUDIO,   handle_voice_message),
                MessageHandler(filters.PHOTO,                   handle_photo_message),
                MessageHandler(filters.Document.ALL,            handle_document_message),
            ],
            PROBLEM_DESCRIPTION: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_problem_description),
                MessageHandler(filters.VOICE | filters.AUDIO,   handle_voice_message),
                MessageHandler(filters.PHOTO,                   handle_photo_message),
                MessageHandler(filters.Document.ALL,            handle_document_message),
            ],
            AI_DIALOG: [
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_ai_dialog),
                MessageHandler(filters.VOICE | filters.AUDIO,   handle_voice_message),
                MessageHandler(filters.PHOTO,                   handle_photo_message),
                MessageHandler(filters.Document.ALL,            handle_document_message),
                CallbackQueryHandler(handle_ai_dialog),
            ],
            DIAGNOSTIC_MODE: [
                CallbackQueryHandler(handle_diagnostic),
                MessageHandler(filters.TEXT & ~filters.COMMAND, handle_clarify_text),
                MessageHandler(filters.VOICE | filters.AUDIO,   handle_voice_message),
                MessageHandler(filters.PHOTO,                   handle_photo_message),
                MessageHandler(filters.Document.ALL,            handle_document_message),
            ],
        },
        fallbacks=[
            CommandHandler("start", start),
            CommandHandler("menu",  cmd_menu),
            CommandHandler("help",  cmd_help),
        ],
        allow_reentry=True,
    )

    app.add_handler(conv_handler)

    async def post_init(application):
        # Загружаем сохранённых пользователей из JSON в AUTH_USERS_SAVED
        global AUTH_USERS_SAVED
        AUTH_USERS_SAVED = load_auth_users()
        logger.info(f"✅ Загружено {len(AUTH_USERS_SAVED)} авторизованных пользователей из файла")

        scheduler = AsyncIOScheduler(timezone="Asia/Almaty")
        # Ежедневный отчёт в 18:00
        scheduler.add_job(
            send_daily_report,
            trigger="cron",
            hour=18,
            minute=0,
            args=[application.bot],
            id="daily_report",
            replace_existing=True,
        )
        # Утренняя рассылка в 8:00
        scheduler.add_job(
            send_morning_briefing,
            trigger="cron",
            hour=8,
            minute=0,
            args=[application.bot],
            id="morning_briefing",
            replace_existing=True,
        )
        scheduler.start()
        logger.info("✅ Планировщик запущен:")
        logger.info("   📊 Ежедневный отчёт → 22:20 (Алматы)")
        logger.info("   ☀️ Утренняя рассылка → 08:00 (Алматы)")
        logger.info(f"   👥 Получатели отчёта: "
                    f"{[v['name'] for v in AUTH_USERS_SAVED.values() if v.get('role') in REPORT_ROLES]}")

    app.post_init = post_init
    logger.info("🚀 Zertex.ai Bot запущен!")
    app.run_polling(drop_pending_updates=True)


# ══════════════════════════════════════════════════════════════════════════════
# МОДУЛЬ ОБУЧЕНИЯ ПЕРСОНАЛА — PromBilimDala
# Добавить этот файл целиком в конец bot.py (перед if __name__ == "__main__":)
# Также обновить show_main_menu и handle_main_menu согласно инструкциям ниже
# ══════════════════════════════════════════════════════════════════════════════

# ─── База учебных материалов ──────────────────────────────────────────────────

TRAINING_DATA = {
    "safety": {
        "title": "🦺 Техника безопасности",
        "short": "ТБ",
        "lessons": [
            {
                "id": "safety_1",
                "title": "Средства защиты при работе со стеклом",
                "text": (
                    "🦺 *Урок 1: Средства индивидуальной защиты*\n\n"
                    "При работе со стеклом ОБЯЗАТЕЛЬНО:\n\n"
                    "🧤 *Перчатки* — защищают от порезов. Работа голыми руками ЗАПРЕЩЕНА.\n\n"
                    "👟 *Защитная обувь* — со стальным носком, защита от падения стекла.\n\n"
                    "👓 *Защитные очки* — при резке, шлифовке, уборке осколков.\n\n"
                    "🦺 *Спецодежда* — рукава опущены, одежда не висит свободно.\n\n"
                    "❌ *ЗАПРЕЩЕНО:*\n"
                    "• Работать без перчаток\n"
                    "• Перемещать стекло над людьми\n"
                    "• Подниматься на оборудование\n"
                    "• Оставлять осколки на полу\n\n"
                    "✅ Помни: стекло режет мгновенно и безболезненно — боль приходит позже!"
                ),
            },
            {
                "id": "safety_2",
                "title": "Действия при бое стекла",
                "text": (
                    "🦺 *Урок 2: Что делать при разбитом стекле*\n\n"
                    "Если стекло разбилось — АЛГОРИТМ ДЕЙСТВИЙ:\n\n"
                    "1️⃣ *ОСТАНОВИСЬ* — не убирай голыми руками\n\n"
                    "2️⃣ *НАДЕНЬ ЗАЩИТУ* — перчатки, очки\n\n"
                    "3️⃣ *ОГРАДИ зону* — предупреди коллег\n\n"
                    "4️⃣ *УБЕРИ осколки* в специальный контейнер для стекла\n\n"
                    "5️⃣ *СООБЩИ мастеру* — зафиксировать инцидент\n\n"
                    "⚠️ *Контейнер для стекла:*\n"
                    "Осколки кладём ТОЛЬКО в специальный контейнер с крышкой.\n"
                    "Обычное мусорное ведро — ЗАПРЕЩЕНО!\n\n"
                    "🚨 *Закалённое стекло* при разрушении даёт мелкие тупые осколки — "
                    "они менее опасны, но убирать нужно так же аккуратно."
                ),
            },
            {
                "id": "safety_3",
                "title": "Хранение и транспортировка стекла",
                "text": (
                    "🦺 *Урок 3: Хранение и транспортировка*\n\n"
                    "📐 *Положение при перемещении:*\n"
                    "Стекло перемещают ТОЛЬКО вертикально или под углом 5–15° к вертикали.\n"
                    "Горизонтально (плашмя) — ЗАПРЕЩЕНО!\n\n"
                    "🚫 *Что запрещено:*\n"
                    "• Перемещать стекло над людьми\n"
                    "• Ставить стекло на угол или кромку\n"
                    "• Допускать взаимное касание листов\n"
                    "• Хранить под прямыми солнечными лучами\n"
                    "• Воздействие влаги и агрессивных веществ\n\n"
                    "📦 *Прокладки:*\n"
                    "Между листами — эластичные прокладки по углам.\n"
                    "Минимальное расстояние между листами в стойке: 200 мм.\n\n"
                    "🌡 *Температура хранения:*\n"
                    "Не ниже +5°C — для стеклопакетов.\n"
                    "Не ближе 0,3 м от отопительных приборов."
                ),
            },
        ],
        "test": [
            {
                "q": "Что обязательно надевать при работе со стеклом?",
                "opts": ["А) Только перчатки", "Б) Перчатки и защитную обувь", "В) Только очки", "Г) Ничего, если работа короткая"],
                "ans": "Б",
            },
            {
                "q": "В каком положении перемещают листы стекла?",
                "opts": ["А) Горизонтально на поддоне", "Б) Под углом 45°", "В) Вертикально или 5–15° к вертикали", "Г) Любым удобным способом"],
                "ans": "В",
            },
            {
                "q": "Куда складывают осколки разбитого стекла?",
                "opts": ["А) В обычное мусорное ведро", "Б) В специальный контейнер для стекла", "В) В картонную коробку", "Г) На улицу"],
                "ans": "Б",
            },
            {
                "q": "Что запрещено делать при погрузке стекла?",
                "opts": ["А) Использовать перчатки", "Б) Перемещать стекло над людьми", "В) Использовать стойки-пирамиды", "Г) Проверять маркировку"],
                "ans": "Б",
            },
            {
                "q": "Какова минимальная температура хранения стеклопакетов?",
                "opts": ["А) −20°C", "Б) 0°C", "В) +5°C", "Г) Температура не нормируется"],
                "ans": "В",
            },
        ],
    },

    "cutting": {
        "title": "✂️ Участок резки",
        "short": "Резка",
        "lessons": [
            {
                "id": "cutting_1",
                "title": "Принцип резки стекла",
                "text": (
                    "✂️ *Урок 1: Как работает резка стекла*\n\n"
                    "Резка стекла — это НЕ разрезание как хлеб.\n"
                    "Это создание микротрещин роликом, по которым стекло раскалывается.\n\n"
                    "📋 *Два этапа:*\n"
                    "1️⃣ Надрез — ролик делает царапину с микротрещинами\n"
                    "2️⃣ Разлом — прикладываем усилие поперёк линии реза\n\n"
                    "🔵 *Три типа трещин:*\n"
                    "• Срединная — ПОЛЕЗНАЯ, по ней идёт разлом\n"
                    "• Поверхностные — вредные, ухудшают качество\n"
                    "• Боковые — вредные, вызывают кривой разлом\n\n"
                    "✅ *Хороший рез:* разлом идёт строго по срединной трещине, "
                    "кромка ровная, без сколов и зазубрин."
                ),
            },
            {
                "id": "cutting_2",
                "title": "Параметры резки и ролики",
                "text": (
                    "✂️ *Урок 2: Ролики и параметры резки*\n\n"
                    "🔧 *Угол заточки ролика зависит от толщины стекла:*\n"
                    "• 4–6 мм → 145°\n"
                    "• 8–19 мм → 155°\n"
                    "• 25 мм → 160°\n\n"
                    "⚙️ *Давление ролика:*\n"
                    "Важнейший параметр! Слишком высокое → сколы и выкрашивание.\n"
                    "При увеличении толщины → увеличивать давление и снижать скорость.\n\n"
                    "💧 *Жидкость для резки:*\n"
                    "• Обычное стекло → водорастворимая\n"
                    "• Low-E стекло (с покрытием) → ТОЛЬКО испаряющаяся\n\n"
                    "⚠️ *Важно:* между резкой и разломом нельзя долго ждать — "
                    "трещина «залечивается» и рез ухудшается."
                ),
            },
            {
                "id": "cutting_3",
                "title": "Типовые проблемы при резке",
                "text": (
                    "✂️ *Урок 3: Проблемы и их решение*\n\n"
                    "❌ *Разлом не по линии реза:*\n"
                    "→ Ролик наклонён или проскальзывает\n"
                    "→ Нет жидкости для резки\n"
                    "→ Слишком высокое давление\n"
                    "Решение: проверить ролик, подачу жидкости, снизить давление\n\n"
                    "❌ *Сколы и выкрашивание кромки:*\n"
                    "→ Ролик проскальзывает\n"
                    "→ Слишком высокое давление\n"
                    "Решение: проверить свободное вращение ролика\n\n"
                    "❌ *Прерывистый, нечёткий рез:*\n"
                    "→ Ролик качается (люфт)\n"
                    "Решение: подтянуть крепление ролика\n\n"
                    "🔴 *Первое правило при любой проблеме:*\n"
                    "Проверь ролик и подачу жидкости!"
                ),
            },
        ],
        "test": [
            {
                "q": "Какой угол заточки ролика нужен для стекла 8–19 мм?",
                "opts": ["А) 110°", "Б) 135°", "В) 145°", "Г) 155°"],
                "ans": "Г",
            },
            {
                "q": "Какую жидкость используют при резке Low-E стекла?",
                "opts": ["А) Водорастворимую", "Б) Только испаряющуюся", "В) Масло машинное", "Г) Воду"],
                "ans": "Б",
            },
            {
                "q": "Что означает «срединная трещина»?",
                "opts": ["А) Вредная трещина в середине стекла", "Б) Полезная трещина по которой идёт правильный разлом", "В) Трещина от удара", "Г) Дефект стекла"],
                "ans": "Б",
            },
            {
                "q": "Почему нельзя долго ждать между резкой и разломом?",
                "opts": ["А) Стекло остывает", "Б) Трещина «залечивается» и рез ухудшается", "В) Жидкость высыхает", "Г) Ролик изнашивается"],
                "ans": "Б",
            },
            {
                "q": "Что делать если рез получился волнообразный?",
                "opts": ["А) Продолжать работу", "Б) Проверить ролик и подачу жидкости для резки", "В) Увеличить скорость", "Г) Уменьшить давление до нуля"],
                "ans": "Б",
            },
        ],
    },

    "tempering": {
        "title": "🔥 Участок закалки",
        "short": "Закалка",
        "lessons": [
            {
                "id": "temp_1",
                "title": "Что такое закалённое стекло",
                "text": (
                    "🔥 *Урок 1: Закалённое стекло*\n\n"
                    "Закалка — нагрев стекла до 650–680°C с последующим "
                    "резким равномерным охлаждением.\n\n"
                    "💪 *Свойства закалённого стекла:*\n"
                    "• Прочность на удар в 5–10 раз выше обычного\n"
                    "• Термостойкость до 180°C\n"
                    "• При разрушении — мелкие ТУПЫЕ осколки (безопасно)\n\n"
                    "🚫 *Что НЕЛЬЗЯ делать с закалённым стеклом:*\n"
                    "• Резать после закалки — НЕВОЗМОЖНО\n"
                    "• Сверлить после закалки — НЕВОЗМОЖНО\n"
                    "• Закаливать повторно — ЗАПРЕЩЕНО (разрушение!)\n\n"
                    "⚠️ *Контроль качества:*\n"
                    "Стенд «Зебра» под углом 60° — проверка оптики.\n"
                    "Молоток 75 г — проверка размера фрагмента (ГОСТ 30698)."
                ),
            },
            {
                "id": "temp_2",
                "title": "Деформации и дефекты",
                "text": (
                    "🔥 *Урок 2: Деформации при закалке*\n\n"
                    "📐 *Вогнутое стекло:*\n"
                    "Нижняя сторона затвердела быстрее верхней.\n"
                    "→ Откорректировать баланс нагрева\n\n"
                    "📐 *Выпуклое стекло:*\n"
                    "Верхняя сторона затвердела быстрее нижней.\n"
                    "→ Увеличить охлаждение сверху\n\n"
                    "〰️ *Волнистое стекло:*\n"
                    "Нормальное явление при горизонтальном нагреве.\n"
                    "Допустимо в пределах норм ГОСТ.\n\n"
                    "⚪ *Следы в виде линз (белые пятна):*\n"
                    "Слишком высокая температура роликов.\n"
                    "→ Снизить температуру роликов\n\n"
                    "🔴 *Постоянно растущие деформации → проблема нагрева.*\n"
                    "🔵 *Постоянные неизменные → проблема охлаждения.*"
                ),
            },
            {
                "id": "temp_3",
                "title": "Загрузка и безопасность печи",
                "text": (
                    "🔥 *Урок 3: Работа с печью NorthGlass*\n\n"
                    "📋 *Перед загрузкой:*\n"
                    "1. Выбрать режим закалки для данной толщины и типа\n"
                    "2. Проверить давление воздуха в секции охлаждения\n"
                    "3. Осмотреть стекло — нет трещин, сколов\n"
                    "4. Нанести маркировку КСС\n\n"
                    "📐 *Загрузка:*\n"
                    "• Стекло загружать ШИРИНОЙ (H) вперёд\n"
                    "• Low-E — покрытием ВВЕРХ\n"
                    "• Расстояние между листами ≥300 мм\n\n"
                    "🚨 *При буксировке стекла в печи:*\n"
                    "→ Нажать кнопку АВАРИЙНОГО СТОПА\n"
                    "→ Вызвать мастера\n"
                    "→ Самостоятельно НЕ устранять!\n\n"
                    "⏰ *После перерыва >4 часов:*\n"
                    "Обязательный холостой прогон печи!"
                ),
            },
        ],
        "test": [
            {
                "q": "При какой температуре происходит закалка стекла?",
                "opts": ["А) 200–300°C", "Б) 400–500°C", "В) 650–680°C", "Г) 800–900°C"],
                "ans": "В",
            },
            {
                "q": "Как загружают стекло в печь закалки?",
                "opts": ["А) Любой стороной", "Б) Длиной вперёд", "В) Шириной (H) вперёд", "Г) Диагонально"],
                "ans": "В",
            },
            {
                "q": "Что делать если стекло забуксовало в печи?",
                "opts": ["А) Вытащить руками", "Б) Нажать аварийный стоп и вызвать мастера", "В) Увеличить скорость подачи", "Г) Подождать пока само выйдет"],
                "ans": "Б",
            },
            {
                "q": "Что означают следы в виде линз на стекле после закалки?",
                "opts": ["А) Норма, не обращать внимания", "Б) Слишком низкая температура", "В) Слишком высокая температура роликов", "Г) Плохое стекло от поставщика"],
                "ans": "В",
            },
            {
                "q": "Можно ли закалить стекло повторно?",
                "opts": ["А) Да, если нужно усилить", "Б) Да, но только один раз", "В) Нет — повторная закалка запрещена", "Г) Да, при температуре ниже 500°C"],
                "ans": "В",
            },
        ],
    },

    "assembly": {
        "title": "🪟 Участок сборки",
        "short": "Сборка",
        "lessons": [
            {
                "id": "asm_1",
                "title": "Конструкция стеклопакета",
                "text": (
                    "🪟 *Урок 1: Устройство стеклопакета*\n\n"
                    "Стеклопакет состоит из:\n"
                    "• Стёкол (2 штуки — однокамерный, 3 — двухкамерный)\n"
                    "• Дистанционной рамки (алюминий или тёплый профиль)\n"
                    "• Первичного герметика — бутил (F ≥ 4 мм)\n"
                    "• Осушителя (молекулярное сито внутри рамки)\n"
                    "• Вторичного герметика (полисульфид/силикон E ≥ 3 мм)\n\n"
                    "📐 *Обозначения:*\n"
                    "СПО — стеклопакет однокамерный\n"
                    "СПД — стеклопакет двухкамерный\n\n"
                    "🔵 *Low-E стекло в однокамерном:*\n"
                    "Покрытие ставится на позицию 3 (внутрь камеры).\n\n"
                    "⚠️ Неправильная ориентация Low-E = стеклопакет не работает!"
                ),
            },
            {
                "id": "asm_2",
                "title": "Герметизация и контроль качества",
                "text": (
                    "🪟 *Урок 2: Герметизация*\n\n"
                    "📏 *Требования к герметизации:*\n"
                    "• Бутил (F): ≥ 4 мм — первичный, внутренний\n"
                    "• Вторичный (E): ≥ 3 мм\n"
                    "• Общая глубина (D): ≥ 9 мм\n"
                    "• Бутил внутрь камеры: не более 2 мм\n\n"
                    "🌡 *Температура бутилового экструдера:*\n"
                    "Норма: 135°C. Прогрев ~40 минут.\n\n"
                    "💧 *Контроль точки росы:*\n"
                    "Испытание НЕ РАНЕЕ чем через 24 часа после изготовления!\n\n"
                    "❌ *БРАК — не отгружать:*\n"
                    "• Конденсат внутри (запотевание) — нарушена герметичность\n"
                    "• Разрывы в слое герметика\n"
                    "• Сколы кромок\n"
                    "• Нечитаемая или отсутствующая маркировка"
                ),
            },
            {
                "id": "asm_3",
                "title": "Линия Forel — работа и безопасность",
                "text": (
                    "🪟 *Урок 3: Линия сборки Forel*\n\n"
                    "🔴 *Перед началом смены проверить:*\n"
                    "• Панель ДИАГНОСТИКА — нет красных аварий\n"
                    "• Уровень герметика (основа + катализатор)\n"
                    "• Давление воздуха: манометр 022 = 6 атм, ролики = 3 атм\n"
                    "• Щётки моечной машины VW — нет стеклянной крошки\n\n"
                    "⚠️ *Безопасность на линии:*\n"
                    "• Загружать стекло ТОЛЬКО в разрешённых зонах\n"
                    "• Запрещено покидать зону сканера при загрузке/выгрузке\n"
                    "• При загрузке — нажать кнопку БЛОКИРОВКА ТРАНСПОРТЁРОВ\n\n"
                    "🧹 *Конец смены:*\n"
                    "• Очистить щётки и конвейер от стеклянной крошки\n"
                    "• Очистить форсунки секции мойки"
                ),
            },
        ],
        "test": [
            {
                "q": "Минимальная глубина нанесения бутила (F)?",
                "opts": ["А) 1 мм", "Б) 2 мм", "В) 4 мм", "Г) 8 мм"],
                "ans": "В",
            },
            {
                "q": "На какую позицию ставят Low-E стекло в однокамерном стеклопакете?",
                "opts": ["А) Позиция 1 (снаружи)", "Б) Позиция 2", "В) Позиция 3 (внутрь камеры)", "Г) Любую"],
                "ans": "В",
            },
            {
                "q": "Через какое время после изготовления проводят испытание точки росы?",
                "opts": ["А) Сразу", "Б) Через 2 часа", "В) Через 12 часов", "Г) Не ранее чем через 24 часа"],
                "ans": "Г",
            },
            {
                "q": "Какая температура бутилового экструдера является нормой?",
                "opts": ["А) 80°C", "Б) 100°C", "В) 135°C", "Г) 180°C"],
                "ans": "В",
            },
            {
                "q": "Что нужно проверить если внутри стеклопакета появился конденсат?",
                "opts": ["А) Ничего — со временем высохнет", "Б) Протереть снаружи", "В) Признать браком, не отгружать, сообщить мастеру ОТК", "Г) Положить в тёплое место"],
                "ans": "В",
            },
        ],
    },

    "shipping": {
        "title": "📦 Участок отгрузки",
        "short": "Отгрузка",
        "lessons": [
            {
                "id": "ship_1",
                "title": "Приёмка и проверка перед отгрузкой",
                "text": (
                    "📦 *Урок 1: Проверка перед отгрузкой*\n\n"
                    "✅ *Алгоритм грузчика при получении наряда:*\n\n"
                    "1️⃣ Проверить наряд: количество, артикул, размеры\n\n"
                    "2️⃣ Осмотреть каждое изделие:\n"
                    "   • Нет трещин и сколов кромки\n"
                    "   • Маркировка присутствует и читаема\n"
                    "   • Нет конденсата внутри (стеклопакеты)\n"
                    "   • Нет посечек и царапин в зоне видимости\n\n"
                    "3️⃣ При обнаружении брака:\n"
                    "   • Отложить в зону брака\n"
                    "   • Зафиксировать дефект\n"
                    "   • Сообщить мастеру\n"
                    "   • Не отгружать!\n\n"
                    "4️⃣ Подготовить транспорт:\n"
                    "   • Чистый кузов, нет острых предметов\n"
                    "   • Установлены стойки-пирамиды\n"
                    "   • Подготовлены ремни и прокладки"
                ),
            },
            {
                "id": "ship_2",
                "title": "Погрузка и крепление",
                "text": (
                    "📦 *Урок 2: Правильная погрузка*\n\n"
                    "📐 *Положение стекла в транспорте:*\n"
                    "Только ВЕРТИКАЛЬНО в стойках-пирамидах!\n"
                    "Горизонтально — ЗАПРЕЩЕНО!\n\n"
                    "🔒 *Крепление:*\n"
                    "• Мягкие ремни без острых металлических частей\n"
                    "• Изделия не должны смещаться и вибрировать\n"
                    "• Прокладки по углам между изделиями\n\n"
                    "📏 *Расстояния:*\n"
                    "Минимум между листами в стойке: 200 мм\n\n"
                    "🌧 *Защита от осадков:*\n"
                    "Воздействие влаги при транспортировке НЕДОПУСТИМО!\n"
                    "При открытом кузове — накрыть плёнкой.\n\n"
                    "✅ *После погрузки проверить:*\n"
                    "Документы (накладная, счёт) совпадают с фактом?"
                ),
            },
        ],
        "test": [
            {
                "q": "Что нужно сделать в первую очередь при получении наряда на отгрузку?",
                "opts": ["А) Сразу начать грузить", "Б) Проверить наряд и осмотреть каждое изделие", "В) Подготовить инструменты", "Г) Позвонить клиенту"],
                "ans": "Б",
            },
            {
                "q": "Как перевозят стеклопакеты в транспорте?",
                "opts": ["А) Горизонтально на поддоне", "Б) Вертикально в стойках-пирамидах", "В) Под углом 45°", "Г) Любым способом"],
                "ans": "Б",
            },
            {
                "q": "Что делать если при осмотре обнаружен скол кромки?",
                "opts": ["А) Отгрузить — клиент не заметит", "Б) Снизить цену и отгрузить", "В) Отложить в зону брака и сообщить мастеру", "Г) Замазать герметиком"],
                "ans": "В",
            },
            {
                "q": "Минимальное расстояние между листами стекла в стойке?",
                "opts": ["А) 50 мм", "Б) 100 мм", "В) 200 мм", "Г) Расстояние не нормируется"],
                "ans": "В",
            },
            {
                "q": "Допустима ли перевозка стеклопакетов в открытом кузове под дождём без укрытия?",
                "opts": ["А) Да, стекло не боится воды", "Б) Да, если недалеко", "В) Нет — воздействие влаги недопустимо", "Г) Да, если тепло"],
                "ans": "В",
            },
        ],
    },
}

# ─── Хранилище прогресса обучения {user_id: {module: {completed, score, date}}} ──
TRAINING_PROGRESS: dict = {}

PASSING_SCORE = 70  # процент для зачёта


def get_training_progress(user_id: str) -> dict:
    return TRAINING_PROGRESS.setdefault(str(user_id), {})


def get_module_by_id(module_id: str) -> dict | None:
    return TRAINING_DATA.get(module_id)


# ─── Показать меню обучения ────────────────────────────────────────────────────

async def show_training_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Главное меню модуля обучения"""
    query = update.callback_query
    if query:
        await query.answer()

    uid = str(update.effective_user.id)
    progress = get_training_progress(uid)

    lines = ["📚 *Модуль обучения персонала*\n"]
    buttons = []

    for mod_id, mod in TRAINING_DATA.items():
        prog = progress.get(mod_id, {})
        if prog.get("passed"):
            status = f"✅ {prog['score']}%"
        elif prog.get("attempted"):
            status = f"❌ {prog.get('score', 0)}% (не зачтено)"
        else:
            status = "📖 Не начат"

        lines.append(f"{mod['title']} — {status}")
        buttons.append([InlineKeyboardButton(
            f"{mod['title']} ({status})",
            callback_data=f"train_module_{mod_id}"
        )])

    # Для руководителей — кнопка «Прогресс сотрудников»
    session = get_session(update.effective_user.id)
    if session.get("role") in ("manager", "project_lead", "shop_chief"):
        buttons.append([InlineKeyboardButton(
            "📊 Прогресс сотрудников", callback_data="train_staff_progress"
        )])

    buttons.append([InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")])

    text = "\n".join(lines)
    if query:
        await query.edit_message_text(text, parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup(buttons))
    else:
        await update.message.reply_text(text, parse_mode="Markdown",
                                        reply_markup=InlineKeyboardMarkup(buttons))
    return MAIN_MENU


async def show_module_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Меню конкретного модуля — теория и тест"""
    query = update.callback_query
    await query.answer()

    mod_id = query.data.replace("train_module_", "")
    mod = get_module_by_id(mod_id)
    if not mod:
        await query.answer("Модуль не найден", show_alert=True)
        return MAIN_MENU

    uid = str(update.effective_user.id)
    prog = get_training_progress(uid).get(mod_id, {})
    status = f"✅ Зачтено ({prog['score']}%)" if prog.get("passed") else (
        f"❌ Не зачтено ({prog.get('score', 0)}%)" if prog.get("attempted") else "Не начат"
    )

    text = (
        f"{mod['title']}\n\n"
        f"📖 Уроков: {len(mod['lessons'])}\n"
        f"📝 Вопросов в тесте: {len(mod['test'])}\n"
        f"🎯 Проходной балл: {PASSING_SCORE}%\n"
        f"📊 Ваш статус: {status}\n\n"
        f"Выберите действие:"
    )

    buttons = [
        [InlineKeyboardButton("📖 Изучить теорию", callback_data=f"train_theory_{mod_id}_0")],
        [InlineKeyboardButton("📝 Пройти тест", callback_data=f"train_test_{mod_id}_0")],
        [InlineKeyboardButton("◀️ К списку модулей", callback_data="open_training")],
        [InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
    ]

    await query.edit_message_text(text, parse_mode="Markdown",
                                  reply_markup=InlineKeyboardMarkup(buttons))
    return MAIN_MENU


async def show_theory_lesson(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает урок теории"""
    query = update.callback_query
    await query.answer()

    parts = query.data.replace("train_theory_", "").split("_")
    # mod_id может содержать _ (напр. safety), lesson_idx последний
    lesson_idx = int(parts[-1])
    mod_id = "_".join(parts[:-1])

    mod = get_module_by_id(mod_id)
    if not mod:
        return MAIN_MENU

    lessons = mod["lessons"]
    if lesson_idx >= len(lessons):
        # Все уроки пройдены — предлагаем тест
        buttons = [
            [InlineKeyboardButton("📝 Перейти к тесту", callback_data=f"train_test_{mod_id}_0")],
            [InlineKeyboardButton("◀️ К модулю", callback_data=f"train_module_{mod_id}")],
            [InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
        ]
        await query.edit_message_text(
            f"✅ *Все уроки по теме «{mod['title']}» изучены!*\n\n"
            f"Теперь пройдите тест для подтверждения знаний.",
            parse_mode="Markdown",
            reply_markup=InlineKeyboardMarkup(buttons)
        )
        return MAIN_MENU

    lesson = lessons[lesson_idx]
    total = len(lessons)
    progress_bar = "▓" * (lesson_idx + 1) + "░" * (total - lesson_idx - 1)

    text = (
        f"📖 *{mod['title']}*\n"
        f"Урок {lesson_idx + 1} из {total}  {progress_bar}\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"{lesson['text']}"
    )

    nav_buttons = []
    row = []
    if lesson_idx > 0:
        row.append(InlineKeyboardButton("⬅️ Назад", callback_data=f"train_theory_{mod_id}_{lesson_idx - 1}"))
    if lesson_idx < total - 1:
        row.append(InlineKeyboardButton("➡️ Далее", callback_data=f"train_theory_{mod_id}_{lesson_idx + 1}"))
    else:
        row.append(InlineKeyboardButton("📝 К тесту →", callback_data=f"train_test_{mod_id}_0"))
    nav_buttons.append(row)
    nav_buttons.append([InlineKeyboardButton("◀️ К модулю", callback_data=f"train_module_{mod_id}")])
    nav_buttons.append([InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")])

    await query.edit_message_text(text, parse_mode="Markdown",
                                  reply_markup=InlineKeyboardMarkup(nav_buttons))
    return MAIN_MENU


async def show_test_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает вопрос теста"""
    query = update.callback_query
    await query.answer()

    parts = query.data.replace("train_test_", "").split("_")
    q_idx = int(parts[-1])
    mod_id = "_".join(parts[:-1])

    mod = get_module_by_id(mod_id)
    if not mod:
        return MAIN_MENU

    questions = mod["test"]
    if q_idx >= len(questions):
        return MAIN_MENU

    q = questions[q_idx]
    total = len(questions)
    progress_bar = "▓" * q_idx + "░" * (total - q_idx)

    text = (
        f"📝 *{mod['title']} — Тест*\n"
        f"Вопрос {q_idx + 1} из {total}  {progress_bar}\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"*{q['q']}*"
    )

    buttons = []
    for opt in q["opts"]:
        btn_cb = f"train_answer_{mod_id}_{q_idx}_{opt[0]}"
        buttons.append([InlineKeyboardButton(opt, callback_data=btn_cb)])
    buttons.append([InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")])

    await query.edit_message_text(text, parse_mode="Markdown",
                                  reply_markup=InlineKeyboardMarkup(buttons))
    return MAIN_MENU


async def handle_test_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обрабатывает ответ на вопрос теста"""
    query = update.callback_query
    await query.answer()

    # Парсим: train_answer_{mod_id}_{q_idx}_{answer}
    data = query.data.replace("train_answer_", "")
    # answer — последний символ
    answer = data[-1]
    rest = data[:-2]  # убираем _X
    parts = rest.split("_")
    q_idx = int(parts[-1])
    mod_id = "_".join(parts[:-1])

    mod = get_module_by_id(mod_id)
    if not mod:
        return MAIN_MENU

    questions = mod["test"]
    q = questions[q_idx]
    correct = (answer == q["ans"])

    # Сохраняем ответ в context.user_data
    key = f"test_{mod_id}"
    if key not in context.user_data:
        context.user_data[key] = {"answers": [], "correct": 0}

    context.user_data[key]["answers"].append({"q": q_idx, "ans": answer, "correct": correct})
    if correct:
        context.user_data[key]["correct"] += 1

    result_icon = "✅" if correct else "❌"
    correct_text = f"Правильно: {q['opts'][[o[0] for o in q['opts']].index(q['ans'])]}" if not correct else ""

    next_idx = q_idx + 1

    if next_idx >= len(questions):
        # Тест завершён
        return await show_test_result(update, context, mod_id, mod)
    else:
        # Следующий вопрос
        feedback = f"{result_icon} {'Верно!' if correct else f'Неверно. {correct_text}'}"
        text = (
            f"📝 *{mod['title']} — Тест*\n"
            f"Вопрос {q_idx + 1} из {len(questions)}\n\n"
            f"{feedback}\n\n"
            f"➡️ Следующий вопрос..."
        )
        buttons = [[InlineKeyboardButton(
            "➡️ Следующий вопрос",
            callback_data=f"train_test_{mod_id}_{next_idx}"
        )]]
        await query.edit_message_text(text, parse_mode="Markdown",
                                      reply_markup=InlineKeyboardMarkup(buttons))
        return MAIN_MENU


async def show_test_result(update: Update, context: ContextTypes.DEFAULT_TYPE,
                           mod_id: str, mod: dict):
    """Показывает результат теста"""
    query = update.callback_query
    uid = str(update.effective_user.id)
    session = get_session(update.effective_user.id)

    key = f"test_{mod_id}"
    test_data = context.user_data.get(key, {"correct": 0, "answers": []})
    total_q = len(mod["test"])
    correct = test_data["correct"]
    score = int((correct / total_q) * 100)
    passed = score >= PASSING_SCORE

    # Сохраняем прогресс
    progress = get_training_progress(uid)
    progress[mod_id] = {
        "passed": passed,
        "score": score,
        "correct": correct,
        "total": total_q,
        "date": datetime.now().strftime("%d.%m.%Y"),
        "attempted": True,
    }

    # Очищаем временные данные теста
    if key in context.user_data:
        del context.user_data[key]

    result_emoji = "🎉" if passed else "😔"
    result_text = "ЗАЧЁТ" if passed else "НЕ ЗАЧТЕНО"
    result_color = "✅" if passed else "❌"

    text = (
        f"{result_emoji} *Результат теста*\n"
        f"*{mod['title']}*\n"
        f"━━━━━━━━━━━━━━━━━━\n\n"
        f"Правильных ответов: *{correct} из {total_q}*\n"
        f"Результат: *{score}%*\n"
        f"Проходной балл: {PASSING_SCORE}%\n\n"
        f"{result_color} *{result_text}*\n\n"
        + (f"Отлично! Знания подтверждены. Результат сохранён." if passed
           else f"Изучи теорию ещё раз и попробуй снова. Нужно набрать {PASSING_SCORE}%.")
    )

    buttons = []
    if not passed:
        buttons.append([InlineKeyboardButton(
            "📖 Повторить теорию",
            callback_data=f"train_theory_{mod_id}_0"
        )])
        buttons.append([InlineKeyboardButton(
            "🔄 Пройти тест снова",
            callback_data=f"train_test_{mod_id}_0"
        )])
    buttons.append([InlineKeyboardButton("◀️ К модулям", callback_data="open_training")])
    buttons.append([InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")])

    await query.edit_message_text(text, parse_mode="Markdown",
                                  reply_markup=InlineKeyboardMarkup(buttons))

    # Уведомить руководителя о результате
    await notify_training_result(context, session, mod["title"], score, passed)

    return MAIN_MENU


async def notify_training_result(context, session: dict, module_name: str,
                                 score: int, passed: bool):
    """Уведомляет руководителей КОНКРЕТНОЙ компании о результате теста"""
    emp_name = session.get("name", "—")
    emp_role = ROLE_NAMES.get(session.get("role", ""), "—")
    # Достаем компанию сотрудника из его сессии
    emp_company = session.get("company", "default") 
    
    now_str = datetime.now().strftime("%d.%m.%Y %H:%M")
    status = "✅ ЗАЧЁТ" if passed else "❌ НЕ ЗАЧТЕНО"

    text = (
        f"📚 *Результат обучения*\n"
        f"🏢 Компания: *{emp_company}*\n\n"
        f"👤 Сотрудник: {emp_name}\n"
        f"💼 Должность: {emp_role}\n"
        f"📖 Модуль: {module_name}\n"
        f"📊 Результат: *{score}%* — {status}\n"
        f"🕐 Дата: {now_str}"
    )

    menu_kb = InlineKeyboardMarkup([[
        InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")
    ]])

    sent = 0
    for uid, info in AUTH_USERS_SAVED.items():
        # ФИЛЬТР: Роль руководителя И совпадение компании
        if info.get("role") in REPORT_ROLES and info.get("company") == emp_company:
            try:
                await context.bot.send_message(
                    int(uid), text,
                    parse_mode="Markdown",
                    reply_markup=menu_kb,
                )
                sent += 1
            except Exception as e:
                logger.warning(f"Уведомление об обучении для {info.get('name')} не доставлено: {e}")
    
    logger.info(f"📚 Результат теста {emp_name} отправлен {sent} руководителям {emp_company}")


async def show_staff_training_progress(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Показывает прогресс обучения ТОЛЬКО сотрудников своей компании"""
    query = update.callback_query
    await query.answer()

    user_id = str(update.effective_user.id)
    # Определяем компанию руководителя, который сделал запрос
    current_user_info = AUTH_USERS_SAVED.get(user_id, {})
    mgr_company = current_user_info.get("company", "default")

    if current_user_info.get("role") not in ("manager", "project_lead", "shop_chief"):
        await query.answer("⛔ Нет доступа", show_alert=True)
        return MAIN_MENU

    lines = [f"📊 *Прогресс обучения: {mgr_company}*\n"]
    mod_titles = {k: v["short"] for k, v in TRAINING_DATA.items()}

    headers = " | ".join(mod_titles.values())
    lines.append(f"Сотрудник | {headers}")
    lines.append("─" * 40)

    # Перебираем ВСЕХ сохраненных пользователей
    for uid, info in AUTH_USERS_SAVED.items():
        # ЕСЛИ компания сотрудника не совпадает с компанией руководителя — ПРОПУСКАЕМ
        if info.get("company") != mgr_company:
            continue
            
        name = info.get("name", "—").split()[0]
        prog = TRAINING_PROGRESS.get(uid, {})
        scores = []
        for mod_id in TRAINING_DATA.keys():
            mp = prog.get(mod_id, {})
            if mp.get("passed"):
                scores.append(f"✅{mp['score']}%")
            elif mp.get("attempted"):
                scores.append(f"❌{mp.get('score', 0)}%")
            else:
                scores.append("—")
        lines.append(f"*{name}*: {' | '.join(scores)}")

    lines.append("\n✅ Зачёт  ❌ Не зачтено  — Не проходил")

    await query.edit_message_text(
        "\n".join(lines),
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup([
            [InlineKeyboardButton("🔄 Обновить", callback_data="train_staff_progress")],
            [InlineKeyboardButton("◀️ К обучению", callback_data="open_training")],
            [InlineKeyboardButton("🏠 Главное меню", callback_data="back_main")],
        ])
    )
    return MAIN_MENU

if __name__ == "__main__":
    main()
