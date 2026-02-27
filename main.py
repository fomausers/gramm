import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram import BaseMiddleware

from aiogram import F, types
from aiogram.filters import CommandStart

from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandObject
import time
import database as db
import economy
import dllse  # Оставили только нужные импорты
import pddsa
import roulette
from mines import mines_router
from donate import donate_router
from help import help_router




# Middleware для регистрации каждого пользователя при любом взаимодействии
class RegistrationMiddleware(BaseMiddleware):
    async def __call__(self, handler, event, data):
        user = data.get('event_from_user')
        if user:
            await db.update_user(user.id, user.full_name, user.username)
        return await handler(event, data)

async def main():
    # Твой токен (лучше не светить его публично)
    bot = Bot(token="8370866682:AAE6CqkoIczzModw5zFTXjepB0D2kFaNO-A")
    dp = Dispatcher()

    # Инициализация БД
    await db.init_db()

    # Регистрация Middleware
    dp.message.outer_middleware(RegistrationMiddleware())


    # Регистрация Роутеров (ПО ОДНОМУ РАЗУ КАЖДЫЙ)
    dp.include_router(economy.router)
    dp.include_router(dllse.router)
    dp.include_router(pddsa.router)
    dp.include_router(roulette.router)
    dp.include_router(mines_router)
    dp.include_router(donate_router)
    dp.include_router(help_router)



    @dp.message(CommandStart(), F.chat.type == "private")
    async def start_cmd(message: types.Message, command: CommandObject):
        user_id = message.from_user.id

        # ПРОВЕРКА: Если пользователь пришел по ссылке за бонусом (start=bonus)
        if command.args == "bonus":
            current_time = int(time.time())
            last_bonus = await db.get_last_bonus(user_id)

            # Проверка 24 часов
            if (current_time - last_bonus) < 86400:
                return await message.answer("Вы уже забирали бонус! Приходите позже.")

            # Начисляем
            await db.add_balance(user_id, 10000)
            await db.update_bonus_time(user_id, current_time)
            return await message.answer(
                "Оплата прошла успешно!\n"
                "Вам начислено: 10 000 GRAM"
            )

        # ОБЫЧНЫЙ СТАРТ (если просто зашли в бота)
        text = (
            "👋 <b>Добро пожаловать!</b>\n\n"
            "<b>GRAM</b> — это развлекательный бот для вашего чата:\n\n"
            "• 🎮 <b>Мини-игры</b>\n\n"
            "Запуская бота, вы автоматически соглашаетесь с условиями использования.\n\n"
            "<a href='https://t.me/rufiil_bot?startgroup&admin=change_info+post_messages+edit_messages+delete_messages+restrict_members+invite_users+pin_messages+promote_members+manage_video_chats+manage_topics+manage_chat'>➕ Добавить бота в чат</a>"
        )

        main_menu = ReplyKeyboardMarkup(
            keyboard=[[
                KeyboardButton(text="донат"),
                KeyboardButton(text="помощь"),
                KeyboardButton(text="бонус")
            ]],
            resize_keyboard=True
        )

        await message.answer(
            text,
            reply_markup=main_menu,
            parse_mode="HTML",
            disable_web_page_preview=True
        )

    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Бот остановлен")