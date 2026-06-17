import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command, Filter
from aiogram.types import Message

# ------------------- НАСТРОЙКИ -------------------
BOT_TOKEN = "8910100229:AAHKomUrMgJn3scMQvs_49aqz90Kc2dDx_o"

# Список ID администраторов (можно добавить сколько угодно)
ADMIN_IDS = [
    7619518281,    # первый админ (ваш ID)
    7868443368     # второй админ
]
# ------------------------------------------------

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Словарь: message_id (сообщения, отправленного админу) -> user_id
user_map = {}

# Фильтр для проверки, является ли отправитель одним из администраторов
class AdminFilter(Filter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in ADMIN_IDS

# ---- Команды ----
@dp.message(Command("start"))
async def start_command(message: Message):
    await message.answer(
        "Добро пожаловать в поддержку Sector Roll. "
        "Отправьте ваше сообщение, и мы ответим вам как можно скорее."
    )

@dp.message(Command("help"))
async def help_command(message: Message):
    await message.answer(
        "Это бот поддержки.\n"
        "Отправьте любое сообщение (текст, фото, видео, документ) – оно будет переслано всем администраторам.\n"
        "Любой администратор может ответить на ваше сообщение, и вы получите его ответ."
    )

# ---- Обработка сообщений от обычных пользователей ----
@dp.message(~AdminFilter())
async def handle_user_message(message: Message):
    user = message.from_user
    user_id = user.id
    username = user.username or "нет username"
    name = user.full_name or "нет имени"
    info_text = f"Сообщение от пользователя ID: {user_id}, Username: @{username}, Имя: {name}\n\n"

    try:
        # Пересылаем сообщение КАЖДОМУ администратору
        for admin_id in ADMIN_IDS:
            if message.text:
                sent = await bot.send_message(admin_id, info_text + message.text)
                user_map[sent.message_id] = user_id

            elif message.photo:
                photo = message.photo[-1]
                caption = info_text + (message.caption or "")
                sent = await bot.send_photo(admin_id, photo=photo.file_id, caption=caption)
                user_map[sent.message_id] = user_id

            elif message.video:
                caption = info_text + (message.caption or "")
                sent = await bot.send_video(admin_id, video=message.video.file_id, caption=caption)
                user_map[sent.message_id] = user_id

            elif message.document:
                caption = info_text + (message.caption or "")
                sent = await bot.send_document(admin_id, document=message.document.file_id, caption=caption)
                user_map[sent.message_id] = user_id

            else:
                await message.reply("Извините, этот тип сообщений пока не поддерживается.")
                return  # выходим, чтобы не дублировать

    except Exception as e:
        await message.reply(f"Произошла ошибка при отправке: {e}")

# ---- Обработка ответов администраторов ----
@dp.message(AdminFilter())
async def handle_admin_reply(message: Message):
    # Администратор отвечает на какое-то сообщение бота
    if not message.reply_to_message:
        return  # игнорируем сообщения без ответа

    replied = message.reply_to_message
    user_id = user_map.get(replied.message_id)

    if not user_id:
        await message.reply("Это сообщение не является частью диалога поддержки.")
        return

    # Отправляем ответ пользователю
    try:
        if message.text:
            await bot.send_message(user_id, message.text)

        elif message.photo:
            await bot.send_photo(user_id, photo=message.photo[-1].file_id, caption=message.caption)

        elif message.video:
            await bot.send_video(user_id, video=message.video.file_id, caption=message.caption)

        elif message.document:
            await bot.send_document(user_id, document=message.document.file_id, caption=message.caption)

        else:
            await message.reply("Не удалось отправить этот тип сообщения пользователю.")

    except Exception as e:
        await message.reply(f"Ошибка при отправке ответа: {e}")

# ---- Запуск ----
async def main():
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())