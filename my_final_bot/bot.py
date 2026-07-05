import asyncio
import logging
from datetime import datetime
from aiogram import Bot, Dispatcher, Router, F
from aiogram.filters import Command, CommandStart
from aiogram.types import (
    Message,
    CallbackQuery,
    ReplyKeyboardMarkup,
    KeyboardButton,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.utils.chat_action import ChatActionSender

from config import token
import storage
import dify

logging.basicConfig(level=logging.INFO)

bot = Bot(token=token)
dp = Dispatcher()
router = Router()
dp.include_router(router)

data = storage.load_data()



def main_menu_keyboard() -> ReplyKeyboardMarkup:
    keyboard = [
        [KeyboardButton(text="💬 Новый диалог"), KeyboardButton(text="📚 История")],
        [KeyboardButton(text="ℹ️ Помощь"), KeyboardButton(text="📊 Статистика")],
    ]
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


def about_inline_keyboard() -> InlineKeyboardMarkup:
    keyboard = [
        [
            InlineKeyboardButton(text="📖 О проекте", callback_data="about_project"),
            InlineKeyboardButton(text="📞 Контакты", callback_data="about_contacts"),
        ],
        [InlineKeyboardButton(text="🌐 Сайт", url="https://dify.ai")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)



@router.message(CommandStart())
async def cmd_start(message: Message):
    user = storage.get_user(data, message.from_user.id, message.from_user.first_name or "")
    storage.reset_conversation(user)
    storage.save_data(data)

    text = (
        f"👋 Здравствуйте, {message.from_user.first_name}!\n\n"
        f"🏥 Я — <b>AI Medical Assistant</b>.\n"
        f"Я помогу подсказать, какое безрецептурное средство подойдёт "
        f"при лёгких симптомах, и отвечу на общие вопросы о здоровье.\n\n"
        f"⚠️ Я не заменяю врача. При серьёзных или длительных симптомах "
        f"обязательно обратитесь к специалисту.\n\n"
        f"Выберите действие в меню ниже 👇"
    )

    await message.answer(text, reply_markup=main_menu_keyboard())



HELP_TEXT = (
    "📋 <b>Список команд</b>\n\n"
    "/start — приветствие и главное меню\n"
    "/help — список всех команд\n"
    "/new — начать новый диалог\n"
    "/history — показать последние сообщения\n"
    "/clear — очистить историю\n"
    "/stats — статистика использования\n"
    "/about — информация о проекте\n"
    "/export — экспорт истории в файл\n\n"
    "✍️ Просто напишите вопрос текстом — я передам его AI-ассистенту."
)


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(HELP_TEXT)


@router.message(F.text == "ℹ️ Помощь")
async def btn_help(message: Message):
    await cmd_help(message)



@router.message(Command("new"))
async def cmd_new(message: Message):
    user = storage.get_user(data, message.from_user.id, message.from_user.first_name or "")
    storage.reset_conversation(user)
    storage.save_data(data)
    await message.answer("🔄 Новый диалог начат! Задавайте вопрос.")


@router.message(F.text == "💬 Новый диалог")
async def btn_new(message: Message):
    await cmd_new(message)



@router.message(Command("history"))
async def cmd_history(message: Message):
    user = storage.get_user(data, message.from_user.id, message.from_user.first_name or "")
    history = user.get("history", [])

    if not history:
        await message.answer("📭 История пуста. Задайте первый вопрос!")
        return

    last_messages = history[-10:]
    lines = ["📚 <b>Последние сообщения:</b>\n"]

    for msg in last_messages:
        role_icon = "🧑" if msg["role"] == "user" else "🤖"
        time = msg.get("time", "")
        lines.append(f"{role_icon} 🕒 {time}: {msg['text']}")

    await message.answer("\n".join(lines))


@router.message(F.text == "📚 История")
async def btn_history(message: Message):
    await cmd_history(message)


@router.message(Command("clear"))
async def cmd_clear(message: Message):
    user = storage.get_user(data, message.from_user.id, message.from_user.first_name or "")
    storage.clear_history(user)
    storage.save_data(data)
    await message.answer("🗑 История очищена.")


@router.message(Command("stats"))
async def cmd_stats(message: Message):
    user = storage.get_user(data, message.from_user.id, message.from_user.first_name or "")
    stats = user.get("stats", {})

    text = (
        "📊 <b>Ваша статистика</b>\n\n"
        f"✉️ Отправлено сообщений: {stats.get('messages_sent', 0)}\n"
        f"🤖 Запросов к AI: {stats.get('requests_to_ai', 0)}\n"
        f"💾 Сохранено сообщений: {stats.get('messages_saved', 0)}"
    )
    await message.answer(text)


@router.message(F.text == "📊 Статистика")
async def btn_stats(message: Message):
    await cmd_stats(message)



@router.message(Command("about"))
async def cmd_about(message: Message):
    text = (
        "ℹ️ <b>О проекте</b>\n\n"
        "🏥 AI Medical Assistant — учебный Telegram-бот на Aiogram, "
        "подключённый к Dify.\n"
        "Помогает с общими вопросами о здоровье и подсказывает "
        "безрецептурные средства при лёгких симптомах.\n\n"
        "⚠️ Не является медицинской консультацией."
    )
    await message.answer(text, reply_markup=about_inline_keyboard())


@router.callback_query(F.data == "about_project")
async def cb_about_project(callback: CallbackQuery):
    await callback.message.answer(
        "📖 Проект создан в учебных целях для демонстрации связки "
        "Telegram Bot + Dify + Knowledge Base."
    )
    await callback.answer()


@router.callback_query(F.data == "about_contacts")
async def cb_about_contacts(callback: CallbackQuery):
    await callback.message.answer("📞 Контакты: свяжитесь с администратором проекта.")
    await callback.answer()



@router.message(Command("export"))
async def cmd_export(message: Message):
    user = storage.get_user(data, message.from_user.id, message.from_user.first_name or "")
    history = user.get("history", [])

    if not history:
        await message.answer("📭 История пуста, экспортировать нечего.")
        return

    filename = f"history_{message.from_user.id}.txt"
    with open(filename, "w", encoding="utf-8") as f:
        for msg in history:
            role = "Вы" if msg["role"] == "user" else "AI"
            f.write(f"[{msg.get('time', '')}] {role}: {msg['text']}\n")

    from aiogram.types import FSInputFile
    await message.answer_document(FSInputFile(filename), caption="📤 Экспорт истории готов.")



@router.message(F.photo)
async def handle_photo(message: Message):
    await message.answer("📷 Пока я не умею работать с фотографиями.")


@router.message(F.document)
async def handle_document(message: Message):
    await message.answer("📄 Документы пока не поддерживаются.")


@router.message(F.sticker)
async def handle_sticker(message: Message):
    await message.answer("Спасибо за стикер 😊")


@router.message(F.voice)
async def handle_voice(message: Message):
    await message.answer("🎤 Пока я не умею распознавать голос.")



@router.message(F.text)
async def handle_text(message: Message):
    user = storage.get_user(data, message.from_user.id, message.from_user.first_name or "")

    storage.add_message(user, "user", message.text)

    async with ChatActionSender.typing(bot=bot, chat_id=message.chat.id):
        result = dify.send_message(
            question=message.text,
            user_id=message.from_user.id,
            conversation_id=user.get("conversation_id", ""),
        )
        user["stats"]["requests_to_ai"] = user["stats"].get("requests_to_ai", 0) + 1

    if result["success"]:
        user["conversation_id"] = result.get("conversation_id") or user.get("conversation_id", "")
        storage.add_message(user, "assistant", result["text"])
        storage.save_data(data)

        time_now = datetime.now().strftime("%H:%M")
        await message.answer(f"{result['text']}\n\n🕒 {time_now}")
    else:
        storage.save_data(data)
        await message.answer(result["text"])



async def main():
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
