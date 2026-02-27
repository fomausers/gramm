import asyncio
from aiogram import Router, F, types, Bot
from aiogram.filters import Command
from aiogram.types import LabeledPrice, PreCheckoutQuery, InlineKeyboardMarkup, InlineKeyboardButton
import database  # Ваша библиотека для работы с БД

donate_router = Router()

# Цены и бонусы (согласно вашему скриншоту)
DONATE_OPTIONS = {
    "don_50": {"stars": 50, "amount": 100000, "label": "50 ⭐ — 100 000 gram"},
    "don_100": {"stars": 100, "amount": 204000, "label": "100 ⭐ — 204 000 gram (+2%)"},
    "don_250": {"stars": 250, "amount": 525000, "label": "250 ⭐ — 525 000 gram (+5%)"},
    "don_500": {"stars": 500, "amount": 1150000, "label": "500 ⭐ — 1 150 000 gram (+10%)"},
    "don_1000": {"stars": 1000, "amount": 2300000, "label": "1000 ⭐ — 2 300 000 gram (+15%)"},
    "don_2500": {"stars": 2500, "amount": 6250000, "label": "2500 ⭐ — 6 250 000 gram (+25%)"},
}




@donate_router.message(F.text.lower() == "донат", F.chat.type == "private")
async def cmd_donate(message: types.Message):
    keyboard = []
    # Проходим по словарю с вариантами доната
    for callback_data, info in DONATE_OPTIONS.items():
        keyboard.append([InlineKeyboardButton(text=info["label"], callback_data=callback_data)])

    markup = InlineKeyboardMarkup(inline_keyboard=keyboard)

    await message.answer(
        "<b>💎 Пополнение баланса GRAM</b>\n\n"
        "Выберите подходящий пакет звёзд для покупки.\n"
        "Если возникли проблемы с пополнением, обратитесь к @xikaasi",
        reply_markup=markup,
        parse_mode="HTML"
    )
@donate_router.callback_query(F.data.startswith("don_"))
async def process_donate_choice(callback: types.CallbackQuery):
    option = DONATE_OPTIONS.get(callback.data)
    if not option:
        return

    # Отправляем инвойс (счёт)
    # Провайдер токен для Stars должен быть пустым ""
    await callback.bot.send_invoice(
        chat_id=callback.from_user.id,
        title="Пополнение GRAM",
        description=f"Покупка {option['amount']:,} gram за {option['stars']} звёзд".replace(',', ' '),
        payload=f"pay_{option['amount']}_{callback.from_user.id}",  # Сохраняем данные в payload
        provider_token="",  # Для Telegram Stars оставляем пустым
        currency="XTR",  # Код валюты для Telegram Stars
        prices=[LabeledPrice(label="XTR", amount=option['stars'])],
        start_parameter="donate"
    )
    await callback.answer()


# Обязательный хэндлер для подтверждения заказа (вызывается перед оплатой)
@donate_router.pre_checkout_query()
async def process_pre_checkout(pre_checkout_query: PreCheckoutQuery):
    await pre_checkout_query.answer(ok=True)


# Хэндлер успешной оплаты
@donate_router.message(F.successful_payment)
async def on_successful_payment(message: types.Message):
    payment_info = message.successful_payment

    # Извлекаем данные из payload
    payload_parts = payment_info.invoice_payload.split("_")
    amount_to_add = int(payload_parts[1])
    user_id = int(payload_parts[2])

    # Начисляем валюту в базу данных
    await database.add_balance(user_id, amount_to_add)

    # Логируем покупку (ID транзакции сохраняем только в БД для админов, пользователю не шлем)
    # telegram_payment_id = payment_info.telegram_payment_charge_id
    # await database.log_donation(user_id, amount_to_add, telegram_payment_id)

    # Форматируем число с пробелами (например: 6 250 000)
    formatted_amount = f"{amount_to_add:,}".replace(',', ' ')

    # Отправляем чистое сообщение без эмодзи
    await message.answer(
        f"Оплата прошла успешно!\n"
        f"Вам начислено: {formatted_amount} GRAM",
        parse_mode="HTML"
    )


