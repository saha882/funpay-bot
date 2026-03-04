import asyncio
import time

from database import (
    create_tables,
    add_account,
    get_accounts,
    connect,
    get_free_account,
    set_price,
    get_price,
    create_users_table,
    get_balance,
    update_balance
)

from aiogram import Bot, Dispatcher, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.filters import CommandStart, Command

# ================= НАСТРОЙКИ =================

BOT_TOKEN = "TOKEN_HERE"
ADMIN_ID = 6657038313

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# ================= КНОПКИ =================

menu_keyboard = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🎮 Accounts")],
        [KeyboardButton(text="📊 Statistics")],
        [KeyboardButton(text="💰 Balance")]
    ],
    resize_keyboard=True
)

# ================= START =================

@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        f"Здравствуйте, {message.from_user.first_name}! 👋",
        reply_markup=menu_keyboard
    )

# ================= БАЛАНС =================

@dp.message(Command("balance"))
@dp.message(F.text == "💰 Balance")
async def balance_handler(message: Message):
    balance = get_balance(message.from_user.id)
    await message.answer(f"💰 Ваш баланс: {balance} руб")

# ================= ПОПОЛНЕНИЕ =================

@dp.message(Command("addbalance"))
async def addbalance_handler(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.strip().split()

    if len(parts) != 3:
        await message.answer("Формат:\n/addbalance user_id сумма")
        return

    _, user_id, amount = parts

    try:
        user_id = int(user_id)
        amount = int(amount)
    except:
        await message.answer("Ошибка в числе.")
        return

    update_balance(user_id, amount)
    await message.answer("✅ Баланс пополнен.")

# ================= ДОБАВИТЬ АККАУНТ =================

@dp.message(Command("add"))
async def add_account_handler(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.strip().split()

    if len(parts) != 4:
        await message.answer("Формат:\n/add CS2 login password")
        return

    _, game, login, password = parts
    add_account(game, login, password)

    await message.answer("✅ Аккаунт добавлен!")

# ================= УСТАНОВКА ЦЕНЫ =================

@dp.message(Command("setprice"))
async def setprice_handler(message: Message):
    if message.from_user.id != ADMIN_ID:
        return

    parts = message.text.strip().split()

    if len(parts) != 3:
        await message.answer("Формат:\n/setprice CS2 300")
        return

    _, game, price = parts

    try:
        price = int(price)
    except:
        await message.answer("Цена должна быть числом.")
        return

    set_price(game, price)
    await message.answer(f"💰 Цена для {game} установлена: {price} руб/час")

# ================= АВТОАРЕНДА =================

@dp.message(Command(commands=["autorent"]))
async def autorent_handler(message: Message):
    print("AUTORENT TRIGGERED")

    parts = message.text.strip().split()

    if len(parts) != 3:
        await message.answer("Формат:\n/autorent CS2 1h\n/autorent CS2 30m")
        return

    _, game, duration = parts

    try:
        if duration.endswith("h"):
            hours = float(duration[:-1])
            minutes = int(hours * 60)
        elif duration.endswith("m"):
            minutes = int(duration[:-1])
        else:
            await message.answer("Укажи время так: 2h или 30m")
            return
    except:
        await message.answer("Ошибка формата времени.")
        return

    price_per_hour = get_price(game)

    if not price_per_hour:
        await message.answer("Цена для этой игры не установлена.")
        return

    cost = int((minutes / 60) * price_per_hour)
    user_balance = get_balance(message.from_user.id)

    if user_balance < cost:
        await message.answer(
            f"❌ Недостаточно средств.\n"
            f"Баланс: {user_balance} руб\n"
            f"Нужно: {cost} руб"
        )
        return

    account = get_free_account(game)

    if not account:
        await message.answer("❌ Свободных аккаунтов нет.")
        return

    account_id, login, password = account
    rent_until = int(time.time()) + minutes * 60

    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "UPDATE accounts SET status='rent', rent_until=? WHERE id=?",
        (rent_until, account_id)
    )

    conn.commit()
    conn.close()

    update_balance(message.from_user.id, -cost)

    asyncio.create_task(rent_timer(account_id, rent_until))

    await message.answer(
        f"🎮 Аккаунт выдан!\n\n"
        f"Логин: {login}\n"
        f"Пароль: {password}\n\n"
        f"⏳ {minutes} минут\n"
        f"💰 Списано: {cost} руб"
    )

# ================= ТАЙМЕР =================

async def rent_timer(account_id, rent_until):
    notified = False

    while True:
        now = int(time.time())
        remaining = rent_until - now

        if remaining <= 0:
            conn = connect()
            cursor = conn.cursor()

            cursor.execute(
                "UPDATE accounts SET status='free', rent_until=NULL WHERE id=?",
                (account_id,)
            )

            conn.commit()
            conn.close()

            await bot.send_message(
                ADMIN_ID,
                f"⛔ Аренда аккаунта {account_id} закончилась!"
            )
            break

        if remaining <= 600 and not notified:
            await bot.send_message(
                ADMIN_ID,
                f"⚠ Через 10 минут закончится аренда аккаунта {account_id}"
            )
            notified = True

        await asyncio.sleep(30)

# ================= ЗАПУСК =================
@dp.message()
async def debug_all(message: Message):
    print("ПОЛУЧЕНО СООБЩЕНИЕ:", message.text)
async def main():
    create_tables()
    create_users_table()
    print("Bot started...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())