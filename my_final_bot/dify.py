import requests
from config import BASE_URL, API_KEY

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",  # исправлено: было 'Context-Type'
}


def send_message(question: str, user_id: int, conversation_id: str = "") -> dict:
    data = {
        "inputs": {},
        "query": question,
        "response_mode": "blocking",
        "conversation_id": conversation_id,
        "user": str(user_id),
    }

    try:
        response = requests.post(
            f"{BASE_URL}/chat-messages",
            headers=HEADERS,
            json=data,
            timeout=30,
        )

        if response.status_code == 200:
            result = response.json()
            return {
                "success": True,
                "text": result.get("answer", ""),
                "conversation_id": result.get("conversation_id"),
            }

        elif response.status_code == 401:
            return {
                "success": False,
                "text": "🔑 Неверный API KEY. Проверьте настройки Dify.",
            }

        elif response.status_code == 404:
            return {
                "success": False,
                "text": "🌐 Неверный URL Dify. Проверьте DIFY_BASE_URL в .env.",
            }

        elif response.status_code == 500:
            return {
                "success": False,
                "text": "⚠️ Ошибка сервера Dify. Попробуйте позже.",
            }

        else:
            return {
                "success": False,
                "text": f"⚠️ Неизвестная ошибка ({response.status_code}). "
                        f"Попробуйте позже.",
            }

    except requests.exceptions.ConnectionError:
        return {
            "success": False,
            "text": "📡 Нет соединения с интернетом. Проверьте сеть и попробуйте снова.",
        }

    except requests.exceptions.Timeout:
        return {
            "success": False,
            "text": "⏱ Сервер Dify не ответил вовремя. Попробуйте ещё раз.",
        }

    except Exception as e:
        return {
            "success": False,
            "text": f"❌ Неизвестная ошибка: {e}",
        }
