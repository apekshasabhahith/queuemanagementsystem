import sqlite3
from pathlib import Path

# Always locate the database in the main project folder
BASE_DIR = Path(__file__).resolve().parent
DATABASE_NAME = BASE_DIR / "queuesmart.db"


def get_connection():

    connection = sqlite3.connect(DATABASE_NAME)
    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            token TEXT UNIQUE NOT NULL,
            service TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Waiting',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


if __name__ == "__main__":

    initialize_database()

    print("Database initialized successfully!")
    print("Database location:", DATABASE_NAME)