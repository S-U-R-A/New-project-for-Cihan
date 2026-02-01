
import sqlite3
import config

class AIMemorySystem:
    
    @staticmethod
    def _get_db():
        return sqlite3.connect(config.DB_PATH)

    @staticmethod
    def ensure_table_exists():
        try:
            with AIMemorySystem._get_db() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS chat_history (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id TEXT,
                        user_name TEXT,
                        message TEXT,
                        response TEXT,
                        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                conn.commit()
        except Exception as e:
            print(f"❌ DB Init Error: {e}")

    @staticmethod
    def save_conversation(user_id, user_name, message, response):
        """Saves a chat exchange to the database."""
        try:
            AIMemorySystem.ensure_table_exists()
            with AIMemorySystem._get_db() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    INSERT INTO chat_history (user_id, user_name, message, response)
                    VALUES (?, ?, ?, ?)
                """, (str(user_id), user_name, message, response))
                conn.commit()
        except Exception as e:
            print(f"❌ Memory Save Error: {e}")

    @staticmethod
    def get_recent_conversation(user_id, limit=5):
        """
        Retrieves recent chat history for a specific user to provide context to the AI.
        Returns a list of message dictionaries suitable for DeepSeek.
        """
        history = []
        try:
            AIMemorySystem.ensure_table_exists()
            with AIMemorySystem._get_db() as conn:
                cursor = conn.cursor()
                cursor.execute("""
                    SELECT message, response FROM chat_history 
                    WHERE user_id = ? 
                    ORDER BY id DESC LIMIT ?
                """, (str(user_id), limit))
                
                rows = cursor.fetchall()
                # Rows are returned newest first (DESC). 
                # We need them oldest first for the conversation flow.
                for row in reversed(rows):
                    # row[0] is user message, row[1] is ai response
                    if row[0]:
                        history.append({"role": "user", "content": row[0]})
                    if row[1]:
                        history.append({"role": "assistant", "content": row[1]})
                    
        except Exception as e:
            print(f"❌ Memory Read Error: {e}")
        
        return history
