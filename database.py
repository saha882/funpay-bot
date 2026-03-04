import sqlite3


def connect():
    return sqlite3.connect("database.db")


def create_tables():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS accounts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game TEXT,
            login TEXT,
            password TEXT,
            status TEXT DEFAULT 'free',
            rent_until INTEGER,
            client_name TEXT,
            total_rent_count INTEGER DEFAULT 0,
            total_earned INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def add_account(game, login, password):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "INSERT INTO accounts (game, login, password) VALUES (?, ?, ?)",
        (game, login, password)
    )

    conn.commit()
    conn.close()


def get_accounts():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM accounts")
    accounts = cursor.fetchall()

    conn.close()
    return accounts


def get_free_account(game):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM accounts WHERE game=? AND status='free' LIMIT 1",
        (game,)
    )

    account = cursor.fetchone()
    conn.close()
    return account
def set_price(game, price):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS prices (
            game TEXT PRIMARY KEY,
            price INTEGER
        )
    """)

    cursor.execute("""
        INSERT INTO prices (game, price)
        VALUES (?, ?)
        ON CONFLICT(game) DO UPDATE SET price=excluded.price
    """, (game, price))

    conn.commit()
    conn.close()


def get_price(game):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT price FROM prices WHERE game=?", (game,))
    result = cursor.fetchone()

    conn.close()

    return result[0] if result else None
# ================= БАЛАНС =================

def create_users_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            balance INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def get_balance(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT balance FROM users WHERE user_id=?", (user_id,))
    result = cursor.fetchone()

    conn.close()

    return result[0] if result else 0


def update_balance(user_id, amount):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO users (user_id, balance)
        VALUES (?, ?)
        ON CONFLICT(user_id) DO UPDATE SET balance = balance + ?
    """, (user_id, amount, amount))

    conn.commit()
    conn.close()
# ================= ТАБЛИЦА ПОЛЬЗОВАТЕЛЕЙ =================

def create_users_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            balance INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def get_balance(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT balance FROM users WHERE user_id=?", (user_id,))
    result = cursor.fetchone()

    conn.close()

    return result[0] if result else 0


def update_balance(user_id, amount):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO users (user_id, balance)
        VALUES (?, ?)
        ON CONFLICT(user_id) DO UPDATE SET balance = balance + ?
    """, (user_id, amount, amount))

    conn.commit()
    conn.close()
def create_users_table():
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            balance INTEGER DEFAULT 0
        )
    """)

    conn.commit()
    conn.close()


def get_balance(user_id):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("SELECT balance FROM users WHERE user_id=?", (user_id,))
    row = cursor.fetchone()

    if row:
        balance = row[0]
    else:
        cursor.execute("INSERT INTO users (user_id, balance) VALUES (?, ?)", (user_id, 0))
        conn.commit()
        balance = 0

    conn.close()
    return balance


def update_balance(user_id, amount):
    conn = connect()
    cursor = conn.cursor()

    cursor.execute("UPDATE users SET balance = balance + ? WHERE user_id=?", (amount, user_id))
    conn.commit()
    conn.close()