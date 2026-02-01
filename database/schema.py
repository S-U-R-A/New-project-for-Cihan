import sqlite3
from config import DB_PATH
import bcrypt

def init_database():
    """Initializes the database with the FULL required schema."""

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Enable foreign keys
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Admin Table (NEW - بەرێوەبەری گشتی)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS admins (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        name TEXT NOT NULL,
        email TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Create default admin if not exists
    admin_exists = cursor.execute("SELECT COUNT(*) FROM admins").fetchone()[0]
    if admin_exists == 0:
        default_password = bcrypt.hashpw("admin123".encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        cursor.execute(
            "INSERT INTO admins (username, password_hash, name, email) VALUES (?, ?, ?, ?)",
            ("admin", default_password, "بەڕێوەبەری گشتی", "admin@kurdistanstudio.co")
        )
        print("✅ Default admin created: username=admin, password=admin123")

    # 2. Teachers Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS teachers (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        phone TEXT UNIQUE,
        email TEXT,
        subject TEXT,
        photo_path TEXT,
        hourly_rate INTEGER NOT NULL DEFAULT 25000,
        pin_hash TEXT NOT NULL,
        telegram_chat_id INTEGER,
        telegram_username TEXT,
        can_change_email INTEGER DEFAULT 0,
        can_change_password INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Add subject column if it doesn't exist (migration)
    try:
        cursor.execute("ALTER TABLE teachers ADD COLUMN subject TEXT;")
        print("✅ Added 'subject' column to teachers table")
    except:
        pass  # Column already exists

    # 3. Classes Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS classes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        teacher_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        start_time TEXT NOT NULL,
        end_time TEXT NOT NULL,
        duration_hours REAL NOT NULL,
        fee INTEGER NOT NULL,
        status TEXT DEFAULT 'scheduled',
        notes TEXT,
        booked_by TEXT DEFAULT 'teacher',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id)
    );
    """)

    # Create index for conflict checking (کەم زیاتر لە هەمان کات)
    cursor.execute("""
    CREATE INDEX IF NOT EXISTS idx_classes_date_time
    ON classes(date, start_time, end_time);
    """)

    # 3. Payments Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS payments (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        teacher_id INTEGER NOT NULL,
        amount INTEGER NOT NULL,
        payment_date TEXT NOT NULL,
        payment_method TEXT,
        notes TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id)
    );
    """)

    # 4. Invoices Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS invoices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        teacher_id INTEGER NOT NULL,
        invoice_number TEXT UNIQUE NOT NULL,
        issue_date TEXT NOT NULL,
        due_date TEXT,
        total_amount INTEGER NOT NULL,
        status TEXT DEFAULT 'unpaid',
        pdf_path TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id)
    );
    """)

    # 5. Settings Table (Enhanced)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS settings (
        key TEXT PRIMARY KEY,
        value TEXT NOT NULL,
        category TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Default settings for debt reminders
    try:
        cursor.execute("INSERT OR IGNORE INTO settings (key, value, category) VALUES (?, ?, ?)",
                      ("debt_threshold", "30000", "reminders"))
        cursor.execute("INSERT OR IGNORE INTO settings (key, value, category) VALUES (?, ?, ?)",
                      ("reminder_interval_days", "7", "reminders"))
        cursor.execute("INSERT OR IGNORE INTO settings (key, value, category) VALUES (?, ?, ?)",
                      ("reminder_enabled", "1", "reminders"))
    except:
        pass

    # 6. Notification Queue (Enhanced)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS notification_queue (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        recipient_id INTEGER NOT NULL,
        recipient_type TEXT DEFAULT 'teacher',
        channel TEXT NOT NULL,
        message TEXT NOT NULL,
        message_type TEXT DEFAULT 'info',
        status TEXT DEFAULT 'pending',
        attempts INTEGER DEFAULT 0,
        scheduled_at TIMESTAMP,
        sent_at TIMESTAMP,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        metadata TEXT
    );
    """)

    # 7. Debt Reminder Log (NEW - بۆ چاودێری ئاگەدارکردنەوەکان)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS debt_reminder_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        teacher_id INTEGER NOT NULL,
        debt_amount INTEGER NOT NULL,
        reminder_sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        channels TEXT NOT NULL,
        FOREIGN KEY (teacher_id) REFERENCES teachers(id)
    );
    """)

    # 7. Chat Messages (For Pro Telegram Features)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER NOT NULL,
        sender_type TEXT NOT NULL, -- 'admin' or 'user'
        message_type TEXT NOT NULL, -- 'text', 'image', 'voice'
        content TEXT, -- Text content or File Path
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Indexes for performance
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_classes_date ON classes(date);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_classes_teacher ON classes(teacher_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_payments_teacher ON payments(teacher_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_notifications_status ON notification_queue(status);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_notifications_recipient ON notification_queue(recipient_id);")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_debt_reminders ON debt_reminder_log(teacher_id);")

    conn.commit()
    conn.close()
    print(f"✅ Database initialized/updated at {DB_PATH}")
    print(f"✅ Tables created: admins, teachers, classes, payments, invoices, settings, notification_queue, debt_reminder_log, chat_messages")

if __name__ == "__main__":
    init_database()