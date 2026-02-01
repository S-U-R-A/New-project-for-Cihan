import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication
import config
import threading

class EmailService:
    @staticmethod
    def send_email(to_email: str, subject: str, body: str, attachment_path: str = None):
        """Sends an email in a separate thread to prevent UI freezing"""
        thread = threading.Thread(
            target=EmailService._send_sync, 
            args=(to_email, subject, body, attachment_path)
        )
        thread.start()

    @staticmethod
    def _send_sync(to_email, subject, body, attachment_path):
        try:
            msg = MIMEMultipart()
            msg['From'] = config.EMAIL_ADDRESS
            msg['To'] = to_email
            msg['Subject'] = subject

            msg.attach(MIMEText(body, 'html'))

            if attachment_path:
                with open(attachment_path, "rb") as f:
                    part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
                part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
                msg.attach(part)

            server = smtplib.SMTP(config.EMAIL_SMTP_SERVER, config.EMAIL_SMTP_PORT)
            server.starttls()
            server.login(config.EMAIL_ADDRESS, config.EMAIL_PASSWORD)
            server.send_message(msg)
            server.quit()
            print(f"📧 Email sent to {to_email}")
        except Exception as e:
            print(f"❌ Email failed: {e}")