import sqlite3
import threading
from datetime import datetime
import os

class TransactionLogger:
    def __init__(self, db_path='logs/transactions.db'):
        self.db_path = db_path
        self.lock = threading.Lock()
        self._init_database()
    
    def _init_database(self):
        db_dir = os.path.dirname(self.db_path)
        if db_dir:
            os.makedirs(db_dir, exist_ok=True)
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS transactions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    action TEXT NOT NULL,
                    item_id TEXT NOT NULL,
                    item_name TEXT,
                    category TEXT,
                    quantity INTEGER,
                    actor TEXT NOT NULL
                )
            ''')
            conn.commit()
    
    def log_transaction(self, action, item, actor):
        with self.lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('''
                        INSERT INTO transactions 
                        (timestamp, action, item_id, item_name, category, quantity, actor)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                    ''', (
                        datetime.now().isoformat(),
                        action,
                        item['id'],
                        item['name'],
                        item['category'],
                        item['quantity'],
                        actor
                    ))
                    conn.commit()
            except Exception as e:
                print(f"Logging error: {e}")
    
    def get_logs(self, limit=100, action_filter=None):
        with self.lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    
                    if action_filter:
                        cursor.execute('''
                            SELECT * FROM transactions 
                            WHERE action = ?
                            ORDER BY id DESC LIMIT ?
                        ''', (action_filter, limit))
                    else:
                        cursor.execute('''
                            SELECT * FROM transactions 
                            ORDER BY id DESC LIMIT ?
                        ''', (limit,))
                    
                    columns = [desc[0] for desc in cursor.description]
                    rows = cursor.fetchall()
                    
                    return [dict(zip(columns, row)) for row in rows]
            except Exception as e:
                print(f"Error fetching logs: {e}")
                return []
    
    def get_statistics(self):
        with self.lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    
                    cursor.execute("SELECT COUNT(*) FROM transactions WHERE action = 'ADD'")
                    total_added = cursor.fetchone()[0]

                    cursor.execute("SELECT COUNT(*) FROM transactions WHERE action = 'REMOVE'")
                    total_removed = cursor.fetchone()[0]

                    cursor.execute("SELECT category, COUNT(*) as count FROM transactions WHERE action = 'ADD' GROUP BY category")
                    category_stats = dict(cursor.fetchall())
                    
                    return {
                        'total_added': total_added,
                        'total_removed': total_removed,
                        'total_transactions': total_added + total_removed,
                        'category_breakdown': category_stats
                    }
            except Exception as e:
                print(f"Error fetching statistics: {e}")
                return {}
    
    def clear_logs(self):
        with self.lock:
            try:
                with sqlite3.connect(self.db_path) as conn:
                    cursor = conn.cursor()
                    cursor.execute('DELETE FROM transactions')
                    conn.commit()
                return True
            except Exception as e:
                print(f"Error clearing logs: {e}")
                return False