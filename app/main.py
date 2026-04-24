import logging
import re
from collections import defaultdict
from datetime import UTC, date, datetime

from fastapi import FastAPI, Header, HTTPException

from app.config import settings
from app.services.max_api import send_message

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(name)s | %(message)s")
logger = logging.getLogger(__name__)

app = FastAPI(title="MAX Demo Safe Bot", version="0.1.0")

states: dict[str, dict] = {}
daily_dialog_counter: dict[date, int] = defaultdict(int)
PHONE_REGEX = re.compile(r"^\+?\d{10,15}$")


def _ensure_demo_guards() -> None:
    if not settings.demo_mode:
        raise RuntimeError("DEMO_MODE must be true. This build is blocked for production usage.")
    now = datetime.now(UTC)
    if settings.demo_expires_at.tzinfo is None:
        expires = settings.demo_expires_at.replace(tzinfo=UTC)
    else:
        expires = settings.demo_expires_at.astimezone(UTC)
    if now > expires:
        raise RuntimeError("Demo period expired. Contact developer for full version.")


def _validate_chat_access(chat_id: str) -> None:
    if settings.demo_require_whitelist:
        if chat_id not in settings.allowed_chat_ids():
            raise HTTPException(status_code=403, detail="Chat is not allowed in demo mode")


def _check_daily_limit() -> None:
    today = datetime.now(UTC).date()
    if daily_dialog_counter[today] >= settings.demo_max_dialogs_per_day:
        raise HTTPException(status_code=429, detail="Daily demo dialog limit reached")


def _get_state(chat_id: str) -> dict:
    if chat_id not in states:
        states[chat_id] = {"step": "idle", "name": "", "phone": "", "goal": ""}
    return states[chat_id]


@app.on_event("startup")
def startup() -> None:
    _ensure_demo_guards()
    logger.info("Demo guards passed, app started")


@app.get("/health")
async def health() -> dict:
    _ensure_demo_guards()
    return {"status": "ok", "mode": "demo-only"}


@app.post("/max/webhook")
async def webhook(update: dict, x_webhook_secret: str = Header(default="")) -> dict:
    _ensure_demo_guards()
    if settings.max_webhook_secret and x_webhook_secret != settings.max_webhook_secret:
        raise HTTPException(status_code=401, detail="Invalid webhook secret")

    message = update.get("message", update)
    chat_id = str(message.get("chat_id", ""))
    text = str(message.get("text", "")).strip()
    lower = text.lower()

    if not chat_id:
        raise HTTPException(status_code=400, detail="chat_id is required")

    _validate_chat_access(chat_id)
    state = _get_state(chat_id)

    if lower == "/start":
        _check_daily_limit()
        daily_dialog_counter[datetime.now(UTC).date()] += 1
        state["step"] = "wait_name"
        await send_message(chat_id, "Тестовый режим. Как вас зовут?")
        return {"ok": True}

    if lower == "/reset":
        states[chat_id] = {"step": "wait_name", "name": "", "phone": "", "goal": ""}
        await send_message(chat_id, "Анкета сброшена. Напишите имя.")
        return {"ok": True}

    if lower in {"/agent_off", "оператор", "человек"}:
        await send_message(chat_id, "Демо: передача человеку отключена. Это тестовая сборка.")
        return {"ok": True}

    if state["step"] == "idle":
        await send_message(chat_id, "Напишите /start для начала теста.")
        return {"ok": True}

    if state["step"] == "wait_name":
        if len(text) < 2:
            await send_message(chat_id, "Имя слишком короткое.")
            return {"ok": True}
        state["name"] = text
        state["step"] = "wait_phone"
        await send_message(chat_id, "Укажите телефон в формате +79991234567")
        return {"ok": True}

    if state["step"] == "wait_phone":
        normalized = re.sub(r"[^\d+]", "", text)
        if not PHONE_REGEX.match(normalized):
            await send_message(chat_id, "Телефон не распознан, попробуйте снова.")
            return {"ok": True}
        state["phone"] = normalized
        state["step"] = "wait_goal"
        await send_message(chat_id, "Опишите цель обращения.")
        return {"ok": True}

    if state["step"] == "wait_goal":
        if len(text) < 5:
            await send_message(chat_id, "Цель слишком короткая.")
            return {"ok": True}
        state["goal"] = text
        state["step"] = "done"
        await send_message(
            chat_id,
            (
                "Спасибо, заявка принята в тестовом режиме.\n"
                f"Имя: {state['name']}\nТелефон: {state['phone']}\nЦель: {state['goal']}\n"
                "CRM и прод-функции в демо отключены."
            ),
        )
        return {"ok": True}

    await send_message(chat_id, "Тест завершен. Для нового прогона: /reset")
    return {"ok": True}
