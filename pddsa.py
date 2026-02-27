from aiogram import Router, F
from aiogram.types import Message
from aiogram.utils.markdown import hbold
import database as db

router = Router()

@router.message(F.text.lower().startswith("п "))
async def transfer_money(message: Message):
    # 1. Проверка на реплай
    if not message.reply_to_message:
        return await message.reply("Ответьте на сообщение того, кому хотите передать GRAM!")

    # 2. Извлекаем сумму
    parts = message.text.split()
    if len(parts) < 2 or not parts[1].isdigit():
        return await message.reply("Использование: П (сумма) реплаем")

    amount = int(parts[1])
    if amount <= 0:
        return await message.reply("Сумма должна быть больше 0!")

    sender_id = message.from_user.id
    target_user = message.reply_to_message.from_user
    target_id = target_user.id

    # Проверка: нельзя переводить самому себе
    if sender_id == target_id:
        return await message.reply("Вы не можете перевести GRAM самому себе!")

    # 3. Работа с БД
    sender_balance = await db.get_balance(sender_id)

    if sender_balance < amount:
        return await message.reply("У вас недостаточно GRAM на балансе!")

    async with db.aiosqlite.connect(db.DB_PATH) as conn:
        # Снимаем у отправителя
        await conn.execute("UPDATE users SET balance = balance - ? WHERE user_id = ?", (amount, sender_id))
        # Добавляем получателю
        await conn.execute("UPDATE users SET balance = balance + ? WHERE user_id = ?", (amount, target_id))
        await conn.commit()

    # 4. Дизайн ответа
    formatted_amount = f"{amount:,}".replace(",", " ")
    sender_mention = message.from_user.mention_html(message.from_user.full_name)
    target_mention = target_user.mention_html(target_user.full_name)

    await message.answer(
        f"{sender_mention} передал {hbold(f'{formatted_amount} GRAM')} для {target_mention}",
        parse_mode="HTML"
    )