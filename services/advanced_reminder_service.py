"""
سێرڤیسی ئاگەدارکردنەوەی پێشکەوتوو بۆ قەرزە کان
Advanced Debt Reminder Service
"""
import time
import threading
from datetime import datetime, timedelta
from database.db import DBManager
from services.finance import FinanceService
from services.email_service import EmailService
import config
import requests


class AdvancedReminderService:
    """سێرڤیسی ئاگەدارکردنەوەی زیرەک بۆ قەرزەکان"""

    def __init__(self):
        self.running = True
        self.check_interval = 3600  # هەر کاتژمێرێک جارێک

    def start(self):
        """دەستپێکردنی سێرڤیس"""
        print("⚡ Advanced Reminder Service Started...")
        while self.running:
            try:
                self.check_and_send_debt_reminders()
            except Exception as e:
                print(f"❌ Reminder Error: {e}")

            # چاوەڕوانی بۆ جاری داهاتوو
            time.sleep(self.check_interval)

    def stop(self):
        """وەستاندنی سێرڤیس"""
        self.running = False

    def get_reminder_settings(self):
        """وەرگرتنی رێکخستنەکانی ئاگەدارکردنەوە"""
        try:
            threshold = DBManager.fetch_one(
                "SELECT value FROM settings WHERE key=?",
                ("debt_threshold",)
            )
            interval = DBManager.fetch_one(
                "SELECT value FROM settings WHERE key=?",
                ("reminder_interval_days",)
            )
            enabled = DBManager.fetch_one(
                "SELECT value FROM settings WHERE key=?",
                ("reminder_enabled",)
            )

            return {
                'threshold': int(threshold['value']) if threshold else 30000,
                'interval_days': int(interval['value']) if interval else 7,
                'enabled': bool(int(enabled['value'])) if enabled else True
            }
        except:
            return {'threshold': 30000, 'interval_days': 7, 'enabled': True}

    def check_and_send_debt_reminders(self):
        """چەک کردن و ناردنی ئاگەدارکردنەوە بۆ قەرزەکان"""
        settings = self.get_reminder_settings()

        # ئەگەر ئاگەدارکردنەوە ناچالاک بوو، بگەڕێوە
        if not settings['enabled']:
            return

        # وەرگرتنی هەموو مامۆستایان
        teachers = DBManager.fetch_all("SELECT * FROM teachers")

        for teacher in teachers:
            try:
                # حیسابکردنی قەرز
                balance = FinanceService.get_teacher_balance(teacher['id'])
                debt = balance.get('debt', 0)

                # چەک کردنی ئاگەدارکردنەوەی پێشوو
                last_reminder = DBManager.fetch_one(
                    """SELECT * FROM debt_reminder_log
                       WHERE teacher_id=?
                       ORDER BY reminder_sent_at DESC LIMIT 1""",
                    (teacher['id'],)
                )

                should_send = False

                # ئەگەر قەرز لە سنوور زیاتر بوو
                if debt >= settings['threshold']:
                    if last_reminder:
                        # چەک کردن کاتەکە
                        last_time = datetime.fromisoformat(last_reminder['reminder_sent_at'])
                        days_passed = (datetime.now() - last_time).days

                        if days_passed >= settings['interval_days']:
                            should_send = True
                    else:
                        # یەکەم جار
                        should_send = True

                # ناردنی ئاگەدارکردنەوە
                if should_send:
                    self.send_debt_reminder(teacher, debt, settings)

            except Exception as e:
                print(f"❌ Error processing teacher {teacher.get('name')}: {e}")

    def send_debt_reminder(self, teacher, debt_amount, settings):
        """ناردنی ئاگەدارکردنەوەی قەرز بە هەموو چەنەلەکان"""
        channels_sent = []

        # 1. ناردن بە تلیگرام
        if teacher.get('telegram_chat_id'):
            try:
                message = self.generate_reminder_message(teacher, debt_amount, settings)
                url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendMessage"
                response = requests.post(
                    url,
                    json={
                        'chat_id': teacher['telegram_chat_id'],
                        'text': message,
                        'parse_mode': 'Markdown'
                    },
                    timeout=10
                )

                if response.status_code == 200:
                    channels_sent.append('telegram')
                    print(f"✅ Telegram reminder sent to {teacher['name']}")
            except Exception as e:
                print(f"❌ Telegram send failed for {teacher['name']}: {e}")

        # 2. ناردن بە ئیمەیڵ
        if teacher.get('email'):
            try:
                subject = "🔔 بیرخەرەوە: قەرزی وانەکانت"
                body = self.generate_email_reminder(teacher, debt_amount, settings)
                EmailService.send_email(teacher['email'], subject, body)
                channels_sent.append('email')
                print(f"✅ Email reminder sent to {teacher['name']}")
            except Exception as e:
                print(f"❌ Email send failed for {teacher['name']}: {e}")

        # 3. زیادکردن بۆ نوتیفیکەیشن Queue ی وێبسایت
        try:
            DBManager.execute_query(
                """INSERT INTO notification_queue
                   (recipient_id, recipient_type, channel, message, message_type, status)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    teacher['id'],
                    'teacher',
                    'web',
                    f"🔔 بیرخەرەوە: قەرزت {debt_amount:,} دینارە",
                    'debt_reminder',
                    'unread'
                )
            )
            channels_sent.append('web')
        except Exception as e:
            print(f"❌ Web notification failed: {e}")

        # 4. تۆمارکردنی لۆگ
        if channels_sent:
            try:
                DBManager.execute_query(
                    """INSERT INTO debt_reminder_log
                       (teacher_id, debt_amount, channels)
                       VALUES (?, ?, ?)""",
                    (teacher['id'], debt_amount, ','.join(channels_sent))
                )
                print(f"📝 Reminder logged for {teacher['name']} - Channels: {channels_sent}")
            except Exception as e:
                print(f"❌ Failed to log reminder: {e}")

    def generate_reminder_message(self, teacher, debt, settings):
        """دروستکردنی نامەی ئاگەدارکردنەوە بۆ تلیگرام"""
        message = f"""
🔔 *بیرخەرەوەی قەرز*

سڵاو *{teacher['name']}* گیان،

ئەم نامەیە بیرخەرەوەیەکی دۆستانەیە کە قەرزت گەیشتووەتە *{debt:,}* دینار.

📊 *زانیاری:*
• سنووری قەرز: {settings['threshold']:,} دینار
• قەرزی ئێستا: {debt:,} دینار

💡 *تکایە هەوڵ بدە لە زووترین کاتدا پارەکە بدەیتەوە.*

بۆ زانیاری زیاتر، سەردانی داشبۆردەکەت بکە یان پەیوەندی بە بەڕێوەبەر بکە.

سوپاس بۆ تێگەیشتنت! 🙏
"""
        return message

    def generate_email_reminder(self, teacher, debt, settings):
        """دروستکردنی نامەی ئاگەدارکردنەوە بۆ ئیمەیڵ"""
        html = f"""
        <div dir='rtl' style='font-family: Arial, sans-serif; padding: 20px; background: #f5f5f5;'>
            <div style='max-width: 600px; margin: 0 auto; background: white; border-radius: 15px; overflow: hidden; box-shadow: 0 5px 15px rgba(0,0,0,0.1);'>

                <!-- Header -->
                <div style='background: linear-gradient(135deg, #047857, #059669); color: white; padding: 30px; text-align: center;'>
                    <h1 style='margin: 0; font-size: 28px;'>🔔 بیرخەرەوەی قەرز</h1>
                </div>

                <!-- Body -->
                <div style='padding: 30px;'>
                    <p style='font-size: 18px; color: #333;'>سڵاو <strong>{teacher['name']}</strong> گیان،</p>

                    <p style='font-size: 16px; color: #666; line-height: 1.6;'>
                        ئەم نامەیە بیرخەرەوەیەکی دۆستانەیە کە قەرزت گەیشتووەتە <strong style='color: #dc2626;'>{debt:,}</strong> دینار.
                    </p>

                    <div style='background: #fef3c7; border-right: 4px solid #f59e0b; padding: 20px; margin: 20px 0; border-radius: 8px;'>
                        <h3 style='margin: 0 0 10px 0; color: #92400e;'>📊 زانیاریەکان:</h3>
                        <ul style='margin: 0; padding-right: 20px; color: #78350f;'>
                            <li>سنووری قەرز: <strong>{settings['threshold']:,}</strong> دینار</li>
                            <li>قەرزی ئێستا: <strong style='color: #dc2626;'>{debt:,}</strong> دینار</li>
                            <li>ئەم ئاگەدارکردنەوەیە هەر <strong>{settings['interval_days']}</strong> ڕۆژ جارێک دێت</li>
                        </ul>
                    </div>

                    <p style='font-size: 16px; color: #666;'>
                        💡 تکایە هەوڵ بدە لە زووترین کاتدا پارەکە بدەیتەوە.
                    </p>

                    <div style='text-align: center; margin: 30px 0;'>
                        <a href='http://localhost:5000/login'
                           style='display: inline-block; background: linear-gradient(135deg, #059669, #047857); color: white; padding: 15px 40px; text-decoration: none; border-radius: 25px; font-size: 16px; font-weight: bold;'>
                            سەردانی داشبۆردەکەت بکە 🚀
                        </a>
                    </div>
                </div>

                <!-- Footer -->
                <div style='background: #f9fafb; padding: 20px; text-align: center; border-top: 1px solid #e5e7eb;'>
                    <p style='margin: 0; color: #6b7280; font-size: 14px;'>
                        سوپاس بۆ تێگەیشتنت! 🙏
                    </p>
                    <p style='margin: 10px 0 0 0; color: #9ca3af; font-size: 12px;'>
                        ستودیۆی کوردستان | Kurdistan Studio
                    </p>
                </div>
            </div>
        </div>
        """
        return html

    def send_test_reminder(self, teacher_id):
        """ناردنی ئاگەدارکردنەوەی تاقیکردنەوە"""
        teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (teacher_id,))
        if not teacher:
            return False

        balance = FinanceService.get_teacher_balance(teacher_id)
        debt = balance.get('debt', 0)
        settings = self.get_reminder_settings()

        self.send_debt_reminder(teacher, debt, settings)
        return True


def run_advanced_reminder_thread():
    """رانکردنی سێرڤیس لە thread-ێکی جیادا"""
    service = AdvancedReminderService()
    service.start()


# For testing
if __name__ == "__main__":
    service = AdvancedReminderService()
    service.check_and_send_debt_reminders()
