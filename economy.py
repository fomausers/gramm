import time
from aiogram import Router, F
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from aiogram.utils.markdown import hbold
import database as db

router = Router()


@router.message(F.text.lower() == "б")
async def show_balance(message: Message):
    user_id = message.from_user.id
    balance = await db.get_balance(user_id)
    last_bonus = await db.get_last_bonus(user_id)

    is_bonus_available = (int(time.time()) - last_bonus) >= 86400

    kb = None

    if is_bonus_available:
        # Получаем юзернейм бота динамически
        bot_user = await message.bot.get_me()
        # Кнопка со ссылкой в ЛС бота
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="🎁 Получить бонус",
                url=f"https://t.me/{bot_user.username}?start=bonus"
            )]
        ])

    name_mention = message.from_user.mention_html(message.from_user.first_name)
    formatted_balance = f"{balance:,}".replace(",", " ")

    await message.answer(
        f"{name_mention}\n"
        f"<b>💰баланс: {formatted_balance} GRAM</b>",
        parse_mode="HTML",
        reply_markup=kb
    )


@router.message(F.text.lower() == "бонус")
async def get_bonus(message: Message):
    user_id = message.from_user.id
    current_time = int(time.time())
    last_bonus = await db.get_last_bonus(user_id)

    seconds_in_day = 86400
    time_passed = current_time - last_bonus

    if time_passed < seconds_in_day:
        seconds_left = seconds_in_day - time_passed
        hours = seconds_left // 3600
        minutes = (seconds_left % 3600) // 60

        # ДОБАВЛЕН parse_mode="HTML"
        return await message.answer(
            f"Вы уже забирали бонус!\n"
            f"Приходите через <b>{hours}ч {minutes}мин</b>",
            parse_mode="HTML"
        )

    # Начисляем бонус
    bonus_amount = 10000
    await db.add_balance(user_id, bonus_amount)
    await db.update_bonus_time(user_id, current_time)

    name_mention = message.from_user.mention_html(message.from_user.first_name)

    # Форматируем число с пробелом
    formatted_bonus = "10 000"

    await message.answer(
        f"{name_mention}, вы получили ежедневный бонус!\n"
        f"Начислено: <b>{formatted_bonus} GRAM</b>",
        parse_mode="HTML"
    )