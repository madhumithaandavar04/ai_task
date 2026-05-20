import sqlite3
from config import settings

DB_PATH=settings.db_path
def get_db():
    """
    Provides a database connection for requests.
    Args:
        None.
    Returns:
        sqlite3.Connection: Database connection.
    """
    conn=sqlite3.connect(DB_PATH,check_same_thread=False)
    conn.row_factory=sqlite3.Row
    try: 
        yield conn
    finally:
        conn.close()   
def init_db():
    """
    Initializes the database and creates tables.
    Args:
        None.
    Returns:
        Creates tables for vocabularies and users if they do not exist.
    """
    conn=sqlite3.connect(DB_PATH)
    cursor=conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS vocabularies (id INTEGER PRIMARY KEY autoincrement,word TEXT,note TEXT,mastered BOOLEAN,meaning TEXT)")
    cursor.execute("CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY autoincrement,name TEXT,username TEXT,password TEXT)")
    conn.commit()
    conn.close()
