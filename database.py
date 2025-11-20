import sqlite3
import json
from datetime import datetime

class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect('telegram_bot.db', check_same_thread=False)
        self.init_database()
    
    def init_database(self):
        # Tabla de estados de usuario
        self.conn.execute('''CREATE TABLE IF NOT EXISTS user_states
                          (user_id INTEGER PRIMARY KEY, 
                           state TEXT, 
                           data TEXT,
                           last_interaction TIMESTAMP)''')
        
        # Tabla de alertas
        self.conn.execute('''CREATE TABLE IF NOT EXISTS alerts
                          (id INTEGER PRIMARY KEY AUTOINCREMENT,
                           user_id INTEGER,
                           alert_type TEXT,
                           message TEXT,
                           timestamp TIMESTAMP)''')
        
        # Tabla de estadísticas
        self.conn.execute('''CREATE TABLE IF NOT EXISTS statistics
                          (date TEXT PRIMARY KEY,
                           messages_processed INTEGER DEFAULT 0,
                           alerts_generated INTEGER DEFAULT 0,
                           users_served INTEGER DEFAULT 0)''')
        
        self.conn.commit()
    
    def get_user_state(self, user_id):
        cursor = self.conn.execute(
            "SELECT state, data FROM user_states WHERE user_id = ?", 
            (user_id,)
        )
        result = cursor.fetchone()
        return result if result else (None, '{}')
    
    def set_user_state(self, user_id, state, data=None):
        data_json = json.dumps(data) if data else '{}'
        self.conn.execute(
            """INSERT OR REPLACE INTO user_states 
               (user_id, state, data, last_interaction) 
               VALUES (?, ?, ?, ?)""",
            (user_id, state, data_json, datetime.now())
        )
        self.conn.commit()
    
    def log_alert(self, user_id, alert_type, message):
        self.conn.execute(
            "INSERT INTO alerts (user_id, alert_type, message, timestamp) VALUES (?, ?, ?, ?)",
            (user_id, alert_type, message, datetime.now())
        )
        self.conn.commit()
    
    def update_statistics(self):
        today = datetime.now().strftime('%Y-%m-%d')
        self.conn.execute(
            """INSERT OR REPLACE INTO statistics (date, messages_processed) 
               VALUES (?, COALESCE((SELECT messages_processed FROM statistics WHERE date = ?), 0) + 1)""",
            (today, today)
        )
        self.conn.commit()

db = DatabaseManager()