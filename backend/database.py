import sqlite3
from contextlib import contextmanager

class DatabaseEngine:
    def __init__(self, db_path="data/nexus.db"):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def get_conn(self):
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        try: yield conn
        finally: conn.close()

    def _init_db(self):
        with self.get_conn() as conn:
            # Users & RBAC
            conn.execute('''CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT UNIQUE, password TEXT, role TEXT)''')
            # Inventory
            conn.execute('''CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT, category TEXT, 
                price REAL, stock INTEGER, description TEXT, rating REAL DEFAULT 5.0)''')
            # Order Logs
            conn.execute('''CREATE TABLE IF NOT EXISTS orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT, username TEXT, 
                total_amount REAL, items_json TEXT, order_date DATETIME DEFAULT CURRENT_TIMESTAMP)''')
            # Community Reviews
            conn.execute('''CREATE TABLE IF NOT EXISTS reviews (
                id INTEGER PRIMARY KEY AUTOINCREMENT, product_id INTEGER, 
                username TEXT, comment TEXT, rating INTEGER)''')
            
            try:
                conn.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'admin')")
                conn.commit()
            except: pass
db = DatabaseEngine()