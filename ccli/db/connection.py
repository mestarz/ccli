# This file will handle the database connection.
import sqlite3

def get_db_connection(db_path):
    conn = sqlite3.connect(db_path)
    return conn
