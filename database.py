import sqlite3
from datetime import datetime

DATABASE_NAME = "macromind.db"

def get_db_connection():
    conn = sqlite3.connect(DATABASE_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db_connection()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS articles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            headline TEXT NOT NULL,
            summary TEXT NOT NULL,
            timestamp DATETIME NOT NULL,
            theme TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def insert_article(headline: str, summary: str, theme: str):
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO articles (headline, summary, timestamp, theme) VALUES (?, ?, ?, ?)",
        (headline, summary, datetime.now().isoformat(), theme),
    )
    conn.commit()
    conn.close()

def get_all_articles():
    conn = get_db_connection()
    articles = conn.execute("SELECT * FROM articles").fetchall()
    conn.close()
    return articles

def get_articles_by_theme(theme: str):
    conn = get_db_connection()
    articles = conn.execute("SELECT * FROM articles WHERE theme = ?", (theme,)).fetchall()
    conn.close()
    return articles
