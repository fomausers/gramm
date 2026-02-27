from aiogram import Router, F, types
from aiogram.filters import Command
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

help_router = Router()

# Главное меню помощи
def get_main_help_kb():
    keyboard = [
        [InlineKeyboardButton(text="🎰 Рулетка", callback_data="help_roulette")],
        [InlineKeyboardButton(text="💣 Мины", callback_data="help_mines")]
    ]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

# Кнопка назад
def get_back_kb():
    keyboard = [[InlineKeyboardButton(text="⬅️ Назад", callback_data="help_main")]]
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

# Объединенный хендлер: реагирует на /help ИЛИ на текст "помощь", "команды"
@help_router.message(Command("help"))
@help_router.message(F.text.lower().in_({"помощь", "команды"}))
async def cmd_help(message: types.Message):
    await message.answer(
        "<b>Выберите опцию для получения справки:</b>",
        reply_markup=get_main_help_kb(),
        parse_mode="HTML"
    )

@help_router.callback_query(F.data == "help_main")
async def process_help_main(callback: types.CallbackQuery):
    await callback.message.edit_text(
        "<b>Выберите опцию для получения справки:</b>",
        reply_markup=get_main_help_kb(),
        parse_mode="HTML"
    )
    await callback.answer()

@help_router.callback_query(F.data == "help_roulette")
async def process_help_roulette(callback: types.CallbackQuery):
    text = (
        "<b>🎰 Помощь по игре Рулетка</b>\n\n"
        "Команда: <code>рулетка [сумма] [тип ставки]</code>\n\n"
        "<b>Типы ставок:</b>\n"
        "• <code>красное</code> / <code>черное</code> — множитель х2\n"
        "• <code>зеро</code> — множитель х36\n"
        "• <code>четное</code> / <code>нечетное</code> — множитель х2\n"
        "• <code>1-18</code> / <code>19-36</code> — множитель х2"
    )
    await callback.message.edit_text(
        text,
        reply_markup=get_back_kb(),
        parse_mode="HTML"
    )
    await callback.answer()

@help_router.callback_query(F.data == "help_mines")
async def process_help_mines(callback: types.CallbackQuery):
    text = (
        "<b>💣 Помощь по игре Мины</b>\n\n"
        "Команда: <code>мины [сумма]</code>\n\n"
        "<b>Правила:</b>\n"
        "1. Введите ставку для начала игры.\n"
        "2. На поле 5х5 спрятано 5 мин.\n"
        "3. Открывайте клетки: за каждую чистую клетку множитель растет.\n"
        "4. Вы можете забрать выигрыш в любой момент или продолжить поиск."
    )
    await callback.message.edit_text(
        text,
        reply_markup=get_back_kb(),
        parse_mode="HTML"
    )
    await callback.answer()