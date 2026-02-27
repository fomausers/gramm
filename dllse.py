from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command
import database as db

router = Router()

# ЗАМЕНИ ЭТОТ ID НА СВОЙ (можно узнать у @userinfobot)
ADMIN_ID = 621856176

@router.message(Command("выдать"))
@router.message(F.text.lower().startswith("выдать"))
async def give_money(message: Message):
    # Проверка на админа
    if message.from_user.id != ADMIN_ID:
        return # Просто игнорируем, если пишет не админ

    # Проверка, что это ответ на сообщение
    if not message.reply_to_message:
        return await message.reply("Ответьте на сообщение того, кому хотите выдать GRAM!")

    # Разбиваем текст, чтобы достать сумму
    # Пример: "Выдать 5000" -> ['Выдать', '5000']
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        return await message.reply("Использование: Выдать (сумма) реплаем")

    amount = int(parts[1])
    target_user = message.reply_to_message.from_user

    # Обновляем баланс в БД
    async with db.aiosqlite.connect(db.DB_PATH) as conn:
        await conn.execute(
            "UPDATE users SET balance = balance + ? WHERE user_id = ?",
            (amount, target_user.id)
        )
        await conn.commit()

    # Красивое уведомление с форматированием суммы
    formatted_amount = f"{amount:,}".replace(",", " ")
    await message.answer(
        f"✅ Администратор выдал {target_user.mention_html(target_user.full_name)}\n"
        f"Сумма: <b>{formatted_amount} GRAM</b>",
        parse_mode="HTML"
    )