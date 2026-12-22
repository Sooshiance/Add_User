import sqlite3
from config import DATABASE_PATH


def connect():
    return sqlite3.connect(DATABASE_PATH)


def initialize_database():

    with connect() as db:

        db.execute("""
        CREATE TABLE IF NOT EXISTS users (

            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            registered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
        """)

        db.execute("""
        CREATE INDEX IF NOT EXISTS idx_username
        ON users(username)
        """)

        db.execute("""
        CREATE TABLE IF NOT EXISTS invitations (

            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            invite_link TEXT NOT NULL,
            status TEXT DEFAULT 'created',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP

        )
        """)


def register_user(user_id, username, first_name):

    with connect() as db:

        db.execute("""
        INSERT INTO users (user_id, username, first_name)
        VALUES (?, ?, ?)

        ON CONFLICT(user_id)
        DO UPDATE SET
            username = excluded.username,
            first_name = excluded.first_name
        """, (user_id, username, first_name))


def find_user(identifier):

    with connect() as db:

        if identifier.startswith("@"):
            username = identifier[1:].lower()

            return db.execute("""
            SELECT user_id, username, first_name
            FROM users
            WHERE LOWER(username) = ?
            """, (username,)).fetchone()

        if identifier.isdigit():

            return db.execute("""
            SELECT user_id, username, first_name
            FROM users
            WHERE user_id = ?
            """, (int(identifier),)).fetchone()

    return None


def save_invitation(user_id, invite_link):

    with connect() as db:

        db.execute("""
        INSERT INTO invitations (user_id, invite_link)
        VALUES (?, ?)
        """, (user_id, invite_link))
