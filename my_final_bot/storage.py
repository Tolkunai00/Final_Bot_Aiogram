import os
import json
from datetime import datetime

STORAGE_FILE = "conversations.json"
MAX_HISTORY_MESSAGES = 50


def load_data() -> dict:
    if os.path.exists(STORAGE_FILE):
        with open(STORAGE_FILE, "r", encoding="utf-8") as f:
            try:
                return json.load(f)
            except json.JSONDecodeError:
                # если файл повреждён/пустой - не роняем программу
                return {}
    return {}


def save_data(data: dict) -> None:
    with open(STORAGE_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_user(data: dict, user_id: int, name: str = "") -> dict:
    user_key = str(user_id)

    if user_key not in data:
        data[user_key] = {
            "name": name,
            "conversation_id": "",
            "history": [],
            "stats": {
                "messages_sent": 0,
                "requests_to_ai": 0,
                "messages_saved": 0,
            },
        }
    else:
        if name and not data[user_key].get("name"):
            data[user_key]["name"] = name

    return data[user_key]


def add_message(user: dict, role: str, text: str) -> None:

    message = {
        "role": role,
        "text": text,
        "time": datetime.now().strftime("%H:%M"),
    }

    user["history"].append(message)

    if len(user["history"]) > MAX_HISTORY_MESSAGES:
        user["history"] = user["history"][-MAX_HISTORY_MESSAGES:]

    user["stats"]["messages_saved"] = len(user["history"])

    if role == "user":
        user["stats"]["messages_sent"] += 1


def reset_conversation(user: dict) -> None:
    user["conversation_id"] = ""


def clear_history(user: dict) -> None:
    user["history"] = []
    user["stats"]["messages_saved"] = 0
