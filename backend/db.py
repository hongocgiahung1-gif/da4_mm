import os
import sqlite3

def connect():
    if url := os.getenv("DA4_DATABASE_URL"):
        import psycopg
        return psycopg.connect(url)
    return sqlite3.connect("da4.db")
