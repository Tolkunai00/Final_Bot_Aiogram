# 🏥 AI Medical Assistant — Telegram Bot (Aiogram + Dify)

Учебный проект: Telegram-бот на Aiogram, подключённый к AI-приложению в Dify
через API. Бот подсказывает безрецептурные средства при лёгких симптомах,
хранит историю диалогов в JSON.

## Структура проекта

```
my_final_bot/
│
├── bot.py                     # Telegram Bot (Aiogram) — вся логика бота
├── dify.py                    # Отправка запросов в Dify
├── storage.py                 # Работа с JSON (conversations.json)
├── config.py                  # Настройки проекта (читает .env)
├── .env                       # Секретные данные (создать самому, не коммитить!)
├── .env.example                # Пример .env для заполнения
├── conversations.json         # Создаётся автоматически при первом запуске
├── requirements.txt           # Зависимости
├── dify_prompt_example.md     # Пример структуры Prompt для Dify
├── knowledge_base_example.md  # Пример документа для Knowledge Base в Dify
└── README.md
```

## Назначение файлов

- **bot.py** — точка входа. Обрабатывает команды (`/start`, `/help`, `/new`,
  `/history`, `/clear`, `/stats`, `/about`, `/export`), клавиатуры (reply и
  inline), любой текст пересылает в Dify через `dify.py`.
- **dify.py** — отдельный модуль для общения с Dify API (`requests.post`),
  обрабатывает ошибки (401, 404, 500, отсутствие интернета).
- **storage.py** — загрузка/сохранение `conversations.json`, функция
  `get_user()`, добавление сообщений с ограничением истории до 50 записей.
- **config.py** — читает `BOT_TOKEN`, `DIFY_API_KEY`, `DIFY_BASE_URL` из `.env`.

## Установка

1. Установите зависимости:
   ```
   pip install -r requirements.txt
   ```

2. Создайте файл `.env` на основе `.env.example` и впишите свои данные:
   ```
   BOT_TOKEN=токен_от_BotFather
   DIFY_API_KEY=ключ_вашего_приложения_в_Dify
   DIFY_BASE_URL=https://api.dify.ai/v1
   ```

3. В Dify:
   - Создайте приложение (Chatflow или Workflow).
   - Вставьте Prompt по структуре из `dify_prompt_example.md`.
   - Загрузите `knowledge_base_example.md` в раздел Knowledge Base
     (или замените его собственным документом, минимум 1 страница текста).
   - Скопируйте API-ключ приложения в `.env`.

4. Запустите бота:
   ```
   python bot.py
   ```

## Основные команды

| Команда   | Действие                                   |
|-----------|---------------------------------------------|
| /start    | Приветствие, сброс диалога, главное меню   |
| /help     | Список всех команд                         |
| /new      | Новый диалог (сброс conversation_id)       |
| /history  | Последние сообщения пользователя           |
| /clear    | Очистить историю                           |
| /stats    | Статистика (сообщения/запросы)             |
| /about    | Информация о проекте + inline-кнопки       |
| /export   | Экспорт истории в текстовый файл           |

## Важно

⚠️ Бот носит учебный/демонстрационный характер. Рекомендации по лекарствам
основаны только на данных из Knowledge Base и не заменяют консультацию врача.
