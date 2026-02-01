"""
سێرڤیسی گشتگیر بۆ هەموو ئاگەدارکردنەوەکان
Universal Notification Service for ALL booking scenarios
"""
import requests
from database.db import DBManager
from services.email_service import EmailService
import config
from datetime import datetime


class NotificationService:
    """
    سێرڤیسێکی تەواو بۆ ناردنی ئاگەدارکردنەوە بە هەموو چەنەلەکان
    Complete notification service for ALL channels
    """

    @staticmethod
    def send_booking_notifications(booking_data: dict, source: str = "web"):
        """
        ناردنی ئاگەدارکردنەوە بۆ تۆماری وانە لە هەموو سۆرسێک

        Args:
            booking_data: {
                'teacher_id': int,
                'teacher_name': str,
                'teacher_email': str,
                'teacher_telegram_id': int,
                'date': str,
                'start_time': str,
                'end_time': str,
                'duration': float,
                'fee': int,
                'class_id': int
            }
            source: 'web' | 'telegram_bot' | 'ai_chat' | 'admin_panel'
        """

        teacher_id = booking_data['teacher_id']
        teacher_name = booking_data['teacher_name']
        teacher_email = booking_data.get('teacher_email')
        telegram_id = booking_data.get('teacher_telegram_id')

        date = booking_data['date']
        start = booking_data['start_time']
        end = booking_data['end_time']
        duration = booking_data['duration']
        fee = booking_data['fee']

        # Get admin email
        admin = DBManager.fetch_one("SELECT email FROM admins LIMIT 1")
        admin_email = admin['email'] if admin else config.EMAIL_ADDRESS

        # زمانی جوان بۆ پەیامەکان
        kurdish_date = NotificationService._format_date_kurdish(date)
        source_text = {
            'web': 'وێبسایت',
            'telegram_bot': 'بۆتی تلیگرام',
            'ai_chat': 'ژیری دەستکردی',
            'admin_panel': 'بەڕێوەبەری گشتی'
        }.get(source, 'سیستەم')

        # ═══════════════════════════════════════════════════════════════
        # 1️⃣ ئاگەداری لە وێبسایت (هەمیشە)
        # ═══════════════════════════════════════════════════════════════
        try:
            DBManager.execute_query(
                """INSERT INTO notification_queue
                   (recipient_id, recipient_type, channel, message, message_type, status)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    teacher_id,
                    'teacher',
                    'web',
                    f"🎓 وانەیەکی نوێ تۆمارکرا لە {source_text}: {kurdish_date} ({start}-{end})",
                    'booking',
                    'unread'
                )
            )
            print(f"✅ Web notification added for {teacher_name}")
        except Exception as e:
            print(f"❌ Web notification failed: {e}")

        # ═══════════════════════════════════════════════════════════════
        # 2️⃣ ئیمەیڵ بۆ مامۆستا (ئەگەر ئیمەیڵی هەبوو)
        # ═══════════════════════════════════════════════════════════════
        if teacher_email:
            try:
                subject = f"🎓 وانەیەکی نوێ تۆمارکرا - {kurdish_date}"
                body = NotificationService._generate_email_html(
                    teacher_name=teacher_name,
                    date=kurdish_date,
                    start=start,
                    end=end,
                    duration=duration,
                    fee=fee,
                    source=source_text
                )
                EmailService.send_email(teacher_email, subject, body)
                print(f"✅ Email sent to teacher: {teacher_email}")
            except Exception as e:
                print(f"❌ Email to teacher failed: {e}")

        # ═══════════════════════════════════════════════════════════════
        # 3️⃣ ئیمەیڵ بۆ بەڕێوەبەری گشتی (هەمیشە)
        # ═══════════════════════════════════════════════════════════════
        if admin_email:
            try:
                subject = f"🔔 تۆماری نوێ - {teacher_name} - {kurdish_date}"
                body = NotificationService._generate_admin_email_html(
                    teacher_name=teacher_name,
                    date=kurdish_date,
                    start=start,
                    end=end,
                    duration=duration,
                    fee=fee,
                    source=source_text
                )
                EmailService.send_email(admin_email, subject, body)
                print(f"✅ Email sent to admin: {admin_email}")
            except Exception as e:
                print(f"❌ Email to admin failed: {e}")

        # ═══════════════════════════════════════════════════════════════
        # 4️⃣ تلیگرام بۆ مامۆستا (ئەگەر chat_id هەبوو)
        # ═══════════════════════════════════════════════════════════════
        if telegram_id and source != 'telegram_bot':  # ئەگەر خودی بۆت نەبوو
            try:
                message = f"""
🎓 *وانەیەکی نوێ تۆمارکرا!*

👤 مامۆستا: {teacher_name}
📅 بەروار: {kurdish_date}
⏰ کات: {start} - {end}
⏱ ماوە: {duration} کاتژمێر
💰 نرخ: {fee:,} دینار

📍 تۆمارکراوە لە: {source_text}

✅ بۆ زانیاری زیاتر سەردانی داشبۆردەکەت بکە.
"""
                url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendMessage"
                requests.post(
                    url,
                    json={'chat_id': telegram_id, 'text': message, 'parse_mode': 'Markdown'},
                    timeout=10
                )
                print(f"✅ Telegram sent to teacher: {telegram_id}")
            except Exception as e:
                print(f"❌ Telegram to teacher failed: {e}")

        print(f"📢 All notifications sent for booking by {teacher_name} via {source}")

    @staticmethod
    def send_cancellation_notifications(cancellation_data: dict, source: str = "web"):
        """
        ناردنی ئاگەدارکردنەوە بۆ هەڵوەشاندنەوەی وانە
        """

        teacher_id = cancellation_data['teacher_id']
        teacher_name = cancellation_data['teacher_name']
        teacher_email = cancellation_data.get('teacher_email')
        telegram_id = cancellation_data.get('teacher_telegram_id')

        date = cancellation_data['date']
        start = cancellation_data['start_time']
        end = cancellation_data['end_time']

        admin = DBManager.fetch_one("SELECT email FROM admins LIMIT 1")
        admin_email = admin['email'] if admin else config.EMAIL_ADDRESS

        kurdish_date = NotificationService._format_date_kurdish(date)
        source_text = {
            'web': 'وێبسایت',
            'telegram_bot': 'بۆتی تلیگرام',
            'ai_chat': 'ژیری دەستکردی',
            'admin_panel': 'بەڕێوەبەری گشتی'
        }.get(source, 'سیستەم')

        # 1. وێبسایت
        try:
            DBManager.execute_query(
                """INSERT INTO notification_queue
                   (recipient_id, recipient_type, channel, message, message_type, status)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    teacher_id,
                    'teacher',
                    'web',
                    f"❌ وانەیەک هەڵوەشایەوە لە {source_text}: {kurdish_date} ({start}-{end})",
                    'cancellation',
                    'unread'
                )
            )
        except Exception as e:
            print(f"❌ Web notification failed: {e}")

        # 2. ئیمەیڵ بۆ مامۆستا
        if teacher_email:
            try:
                subject = f"❌ هەڵوەشاندنەوەی وانە - {kurdish_date}"
                body = f"""
                <div dir='rtl' style='font-family: Arial; padding: 20px; background: #fef2f2;'>
                    <h2 style='color: #dc2626;'>وانەیەک هەڵوەشایەوە</h2>
                    <p>سڵاو {teacher_name} گیان،</p>
                    <p>وانەکەت لە <strong>{kurdish_date}</strong> کات <strong>{start} - {end}</strong> هەڵوەشایەوە.</p>
                    <p>هەڵوەشێنراوە لە: <strong>{source_text}</strong></p>
                </div>
                """
                EmailService.send_email(teacher_email, subject, body)
            except Exception as e:
                print(f"❌ Email failed: {e}")

        # 3. ئیمەیڵ بۆ بەڕێوەبەر
        if admin_email:
            try:
                subject = f"🔔 هەڵوەشاندنەوە - {teacher_name} - {kurdish_date}"
                body = f"""
                <div dir='rtl' style='font-family: Arial; padding: 20px;'>
                    <h2>وانەیەک هەڵوەشایەوە</h2>
                    <p>مامۆستا: <strong>{teacher_name}</strong></p>
                    <p>بەروار: <strong>{kurdish_date}</strong></p>
                    <p>کات: <strong>{start} - {end}</strong></p>
                    <p>هەڵوەشێنراوە لە: <strong>{source_text}</strong></p>
                </div>
                """
                EmailService.send_email(admin_email, subject, body)
            except Exception as e:
                print(f"❌ Email to admin failed: {e}")

        # 4. تلیگرام بۆ مامۆستا
        if telegram_id and source != 'telegram_bot':
            try:
                message = f"""
❌ *وانەیەک هەڵوەشایەوە*

👤 مامۆستا: {teacher_name}
📅 بەروار: {kurdish_date}
⏰ کات: {start} - {end}

📍 هەڵوەشێنراوە لە: {source_text}
"""
                url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendMessage"
                requests.post(
                    url,
                    json={'chat_id': telegram_id, 'text': message, 'parse_mode': 'Markdown'},
                    timeout=10
                )
            except Exception as e:
                print(f"❌ Telegram failed: {e}")

    @staticmethod
    def send_payment_notifications(payment_data: dict):
        """
        ناردنی ئاگەدارکردنەوە بۆ دانەوەی پارە
        """
        teacher_id = payment_data['teacher_id']
        teacher_name = payment_data['teacher_name']
        teacher_email = payment_data.get('teacher_email')
        telegram_id = payment_data.get('teacher_telegram_id')
        amount = payment_data['amount']

        admin = DBManager.fetch_one("SELECT email FROM admins LIMIT 1")
        admin_email = admin['email'] if admin else config.EMAIL_ADDRESS

        # 1. وێبسایت
        try:
            DBManager.execute_query(
                """INSERT INTO notification_queue
                   (recipient_id, recipient_type, channel, message, message_type, status)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (
                    teacher_id,
                    'teacher',
                    'web',
                    f"💰 پارەدانێکی نوێ: {amount:,} دینار",
                    'payment',
                    'unread'
                )
            )
        except Exception as e:
            print(f"❌ Web notification failed: {e}")

        # 2. ئیمەیڵ بۆ مامۆستا
        if teacher_email:
            try:
                subject = f"💰 پارەدانێکی نوێ - {amount:,} دینار"
                body = f"""
                <div dir='rtl' style='font-family: Arial; padding: 20px; background: #f0fdf4;'>
                    <h2 style='color: #10b981;'>پارەدانێکی نوێ</h2>
                    <p>سڵاو {teacher_name} گیان،</p>
                    <p>بڕی <strong>{amount:,}</strong> دینار بۆ حسابەکەت تۆمارکرا.</p>
                    <p>سوپاس بۆ هاوکاریت! 🙏</p>
                </div>
                """
                EmailService.send_email(teacher_email, subject, body)
            except Exception as e:
                print(f"❌ Email failed: {e}")

        # 3. تلیگرام
        if telegram_id:
            try:
                message = f"""
💰 *پارەدانێکی نوێ!*

👤 مامۆستا: {teacher_name}
💵 بڕ: {amount:,} دینار

✅ بڕەکە بۆ حسابەکەت تۆمارکرا.
سوپاس! 🙏
"""
                url = f"https://api.telegram.org/bot{config.BOT_TOKEN}/sendMessage"
                requests.post(
                    url,
                    json={'chat_id': telegram_id, 'text': message, 'parse_mode': 'Markdown'},
                    timeout=10
                )
            except Exception as e:
                print(f"❌ Telegram failed: {e}")

    @staticmethod
    def _format_date_kurdish(date_str: str) -> str:
        """گۆڕینی بەروار بۆ فۆرماتی کوردی"""
        try:
            dt = datetime.strptime(date_str, "%Y-%m-%d")
            kurdish_months = [
                'کانوونی دووەم', 'شوبات', 'ئازار', 'نیسان',
                'ئایار', 'حوزەیران', 'تەمموز', 'ئاب',
                'ئەیلوول', 'تشرینی یەکەم', 'تشرینی دووەم', 'کانوونی یەکەم'
            ]
            kurdish_days = ['یەکشەممە', 'دووشەممە', 'سێشەممە', 'چوارشەممە',
                           'پێنجشەممە', 'هەینی', 'شەممە']

            day_name = kurdish_days[dt.weekday()]
            month_name = kurdish_months[dt.month - 1]

            return f"{day_name} {dt.day} {month_name} {dt.year}"
        except:
            return date_str

    @staticmethod
    def _generate_email_html(teacher_name, date, start, end, duration, fee, source):
        """دروستکردنی HTML جوان بۆ ئیمەیڵی مامۆستا"""
        return f"""
        <div dir='rtl' style='font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px; border-radius: 20px;'>
            <div style='background: white; border-radius: 15px; padding: 30px; box-shadow: 0 10px 30px rgba(0,0,0,0.2);'>
                <h1 style='color: #667eea; text-align: center; margin-bottom: 20px;'>🎓 وانەیەکی نوێ تۆمارکرا!</h1>

                <div style='background: linear-gradient(135deg, #f0f9ff, #e0f2fe); padding: 20px; border-radius: 10px; margin: 20px 0;'>
                    <h2 style='color: #1e40af; margin-top: 0;'>سڵاو {teacher_name} گیان! 👋</h2>
                    <p style='font-size: 16px; line-height: 1.8;'>
                        وانەیەکی نوێت بەسەرکەوتوویی تۆمارکرا لە <strong style='color: #7c3aed;'>{source}</strong>
                    </p>
                </div>

                <table style='width: 100%; border-collapse: collapse; margin: 20px 0;'>
                    <tr style='background: #f9fafb;'>
                        <td style='padding: 15px; border: 1px solid #e5e7eb; font-weight: bold;'>📅 بەروار</td>
                        <td style='padding: 15px; border: 1px solid #e5e7eb;'>{date}</td>
                    </tr>
                    <tr>
                        <td style='padding: 15px; border: 1px solid #e5e7eb; font-weight: bold;'>⏰ کات</td>
                        <td style='padding: 15px; border: 1px solid #e5e7eb;'>{start} - {end}</td>
                    </tr>
                    <tr style='background: #f9fafb;'>
                        <td style='padding: 15px; border: 1px solid #e5e7eb; font-weight: bold;'>⏱ ماوە</td>
                        <td style='padding: 15px; border: 1px solid #e5e7eb;'>{duration} کاتژمێر</td>
                    </tr>
                    <tr>
                        <td style='padding: 15px; border: 1px solid #e5e7eb; font-weight: bold;'>💰 نرخ</td>
                        <td style='padding: 15px; border: 1px solid #e5e7eb; color: #10b981; font-weight: bold; font-size: 18px;'>{fee:,} دینار</td>
                    </tr>
                </table>

                <div style='background: #fef3c7; border-right: 4px solid #f59e0b; padding: 15px; border-radius: 8px; margin: 20px 0;'>
                    <p style='margin: 0; color: #92400e;'>
                        💡 <strong>تێبینی:</strong> بۆ زانیاری زیاتر و بینینی هەموو وانەکانت، سەردانی داشبۆردەکەت بکە.
                    </p>
                </div>

                <div style='text-align: center; margin-top: 30px;'>
                    <a href='http://localhost:5000/login' style='display: inline-block; background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 15px 40px; text-decoration: none; border-radius: 25px; font-weight: bold; box-shadow: 0 5px 15px rgba(102, 126, 234, 0.4);'>
                        سەردانی داشبۆردەکەت بکە 🚀
                    </a>
                </div>

                <hr style='border: none; border-top: 1px solid #e5e7eb; margin: 30px 0;'>

                <p style='text-align: center; color: #6b7280; font-size: 14px;'>
                    سوپاس بۆ هاوکاریت! 🙏<br>
                    <strong>ستودیۆی کوردستان</strong>
                </p>
            </div>
        </div>
        """

    @staticmethod
    def _generate_admin_email_html(teacher_name, date, start, end, duration, fee, source):
        """دروستکردنی HTML بۆ ئیمەیڵی بەڕێوەبەر"""
        return f"""
        <div dir='rtl' style='font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto; background: #f9fafb; padding: 20px;'>
            <div style='background: white; border-radius: 15px; padding: 30px; box-shadow: 0 5px 15px rgba(0,0,0,0.1);'>
                <div style='background: linear-gradient(135deg, #667eea, #764ba2); color: white; padding: 20px; border-radius: 10px; text-align: center;'>
                    <h1 style='margin: 0;'>🔔 تۆماری نوێ</h1>
                </div>

                <div style='margin: 20px 0; padding: 20px; background: #eff6ff; border-radius: 10px;'>
                    <h2 style='color: #1e40af; margin-top: 0;'>زانیاری تۆمارەکە:</h2>
                    <p><strong>👤 مامۆستا:</strong> {teacher_name}</p>
                    <p><strong>📅 بەروار:</strong> {date}</p>
                    <p><strong>⏰ کات:</strong> {start} - {end}</p>
                    <p><strong>⏱ ماوە:</strong> {duration} کاتژمێر</p>
                    <p><strong>💰 نرخ:</strong> {fee:,} دینار</p>
                    <p><strong>📍 تۆمارکراوە لە:</strong> <span style='color: #7c3aed; font-weight: bold;'>{source}</span></p>
                </div>

                <p style='text-align: center; color: #6b7280; font-size: 14px;'>
                    ستودیۆی کوردستان - سیستەمی ئاگەدارکردنەوە
                </p>
            </div>
        </div>
        """
