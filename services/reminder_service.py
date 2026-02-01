import time
import requests
import threading
from datetime import datetime, timedelta
from database.db import DBManager
import config

class ReminderService:
    def __init__(self):
        self.running = True

    def start(self):
        print("⏰ Reminder Service Started...")
        while self.running:
            try:
                self.check_upcoming_classes()
            except Exception as e:
                print(f"Reminder Error: {e}")
            time.sleep(60) # Check every minute

    def check_upcoming_classes(self):
        # Look for classes starting in ~1 hour (between 55 and 65 mins from now)
        now = datetime.now()
        target_time = now + timedelta(hours=1)
        
        # Get pending classes for today
        today_str = now.strftime("%Y-%m-%d")
        
        # Get all classes for today that haven't been notified
        query = "SELECT * FROM classes WHERE date=? AND status='scheduled' AND is_notified=0"
        classes = DBManager.fetch_all(query, (today_str,))
        
        for cls in classes:
            class_time = datetime.strptime(f"{cls['date']} {cls['start_time']}", "%Y-%m-%d %H:%M")
            time_diff = (class_time - now).total_seconds() / 60 # Minutes
            
            # If class is in about 60 mins (50 to 70 range to be safe)
            if 50 <= time_diff <= 70:
                self.send_reminder(cls)

    def send_reminder(self, cls):
        teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (cls['teacher_id'],))
        
        if teacher and teacher['telegram_chat_id']:
            msg = (
                f"🔔 **بیرخەرەوەی وانە**\n\n"
                f"مامۆستا {teacher['name']} گیان،\n"
                f"نزیکەی ١ کاتژمێری تر وانەت هەیە لە ستۆدیۆ.\n"
                f"⏰ کات: {cls['start_time']}\n"
                f"هیوای سەرکەوتن!"
            )
            
            # Send via Telegram API directly (Thread safe)
            url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendMessage"
            requests.post(url, json={'chat_id': teacher['telegram_chat_id'], 'text': msg})
            
            print(f"✅ Reminder sent to {teacher['name']}")
            
            # Mark as notified
            DBManager.execute_query("UPDATE classes SET is_notified=1 WHERE id=?", (cls['id'],))

def run_reminder_thread():
    service = ReminderService()
    service.start()
