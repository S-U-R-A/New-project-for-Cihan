from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from functools import wraps
import config
from database.db import DBManager
from services.scheduler import SchedulerService
from services.finance import FinanceService
from services.ai_service import AIService
from services.email_service import EmailService
from services.notification_service import NotificationService
import bcrypt
import logging
from waitress import serve 

log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

app = Flask(__name__, template_folder='templates', static_folder='static')
app.secret_key = config.SECRET_KEY

@app.after_request
def add_header(response):
    response.headers["Content-Type"] = "text/html; charset=utf-8"
    return response

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'teacher_id' not in session: return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session: return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    if 'admin_id' in session: return redirect(url_for('admin_dashboard'))
    if 'teacher_id' in session: return redirect(url_for('dashboard'))
    return redirect(url_for('login'))

# ═══════════════════════════════════════════════════════════════
# ADMIN ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        admin = DBManager.fetch_one("SELECT * FROM admins WHERE username = ?", (username,))

        if admin:
            try:
                if bcrypt.checkpw(password.encode('utf-8'), admin['password_hash'].encode('utf-8')):
                    session['admin_id'] = admin['id']
                    session['admin_name'] = admin['name']
                    return redirect(url_for('admin_dashboard'))
                else:
                    flash('وشەی نهێنی هەڵەیە', 'danger')
            except:
                flash('کێشەیەک ڕوویدا', 'danger')
        else:
            flash('ناوی بەکارهێنەر هەڵەیە', 'danger')

    return render_template('admin_login.html')

@app.route('/admin/logout')
def admin_logout():
    session.pop('admin_id', None)
    session.pop('admin_name', None)
    return redirect(url_for('admin_login'))

@app.route('/admin/dashboard')
@admin_required
def admin_dashboard():
    # وەرگرتنی ئاماری گشتی
    total_teachers = DBManager.fetch_one("SELECT COUNT(*) as count FROM teachers")['count']
    total_classes = DBManager.fetch_one("SELECT COUNT(*) as count FROM classes WHERE status='scheduled'")['count']
    total_revenue = DBManager.fetch_one("SELECT SUM(fee) as total FROM classes WHERE status='scheduled'")['total'] or 0
    total_paid = DBManager.fetch_one("SELECT SUM(amount) as total FROM payments")['total'] or 0
    total_debt = total_revenue - total_paid

    # وەرگرتنی لیستی مامۆستایان
    teachers = DBManager.fetch_all("SELECT * FROM teachers ORDER BY created_at DESC")

    # وەرگرتنی رێکخستنەکانی ئاگەدارکردنەوە
    debt_threshold = DBManager.fetch_one("SELECT value FROM settings WHERE key='debt_threshold'")
    reminder_interval = DBManager.fetch_one("SELECT value FROM settings WHERE key='reminder_interval_days'")
    reminder_enabled = DBManager.fetch_one("SELECT value FROM settings WHERE key='reminder_enabled'")

    settings = {
        'debt_threshold': int(debt_threshold['value']) if debt_threshold else 30000,
        'reminder_interval_days': int(reminder_interval['value']) if reminder_interval else 7,
        'reminder_enabled': bool(int(reminder_enabled['value'])) if reminder_enabled else True
    }

    return render_template('admin_dashboard.html',
                         admin_name=session.get('admin_name'),
                         total_teachers=total_teachers,
                         total_classes=total_classes,
                         total_revenue=total_revenue,
                         total_paid=total_paid,
                         total_debt=total_debt,
                         teachers=teachers,
                         settings=settings)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        phone = request.form['phone']
        pin = request.form['pin']
        teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE phone = ?", (phone,))
        if teacher:
            try:
                if bcrypt.checkpw(pin.encode('utf-8'), teacher['pin_hash'].encode('utf-8')):
                    session['teacher_id'] = teacher['id']
                    session['teacher_name'] = teacher['name']
                    return redirect(url_for('dashboard'))
                else: flash('PIN کۆد هەڵەیە', 'danger')
            except: flash('کێشەیەک لە PIN کۆد هەیە', 'danger')
        else: flash('ئەم ژمارەیە تۆمار نەکراوە', 'danger')   
    return render_template('login.html', admin_contact=config.ADMIN_CONTACT)

@app.route('/logout')
def logout(): session.clear(); return redirect(url_for('login'))

@app.route('/dashboard')
@login_required
def dashboard():
    t_id = session['teacher_id']
    teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (t_id,))
    balance = FinanceService.get_teacher_balance(t_id)
    classes = DBManager.fetch_all("SELECT * FROM classes WHERE teacher_id=? AND date >= DATE('now') ORDER BY date ASC, start_time ASC", (t_id,))
    return render_template('dashboard.html', teacher=teacher, balance=balance, classes=classes)

@app.route('/book', methods=['POST'])
@login_required
def book_class():
    t_id = session['teacher_id']
    date = request.form['date']
    start = request.form['start_time']
    end = request.form['end_time']

    # چەککردنی کاتەکان
    s_h = int(start.split(':')[0])
    e_h = int(end.split(':')[0])

    if s_h < config.OPENING_HOUR or e_h > config.CLOSING_HOUR:
        return jsonify({
            'success': False,
            'message': f'تەنها لە نێوان {config.OPENING_HOUR}:00 - {config.CLOSING_HOUR}:00 دەتوانی تۆمار بکەیت'
        })

    # چەککردنی conflict بە شێوەیەکی گلۆباڵ (هەموو مامۆستایان)
    conflict = SchedulerService.check_conflict(t_id, date, start, end, check_global=True)
    if conflict['conflict']:
        return jsonify({'success': False, 'message': conflict['message']})

    teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (t_id,))
    rate = teacher['hourly_rate'] if teacher else config.DEFAULT_HOURLY_RATE
    duration, fee = SchedulerService.calculate_fee(start, end, rate)

    query = "INSERT INTO classes (teacher_id, date, start_time, end_time, duration_hours, fee, status, booked_by) VALUES (?, ?, ?, ?, ?, ?, 'scheduled', 'teacher')"
    if DBManager.execute_query(query, (t_id, date, start, end, duration, fee)):
        # ناردنی ئاگەدارکردنەوە بە هەموو چەنەلەکان
        NotificationService.send_booking_notifications({
            'teacher_id': t_id,
            'teacher_name': teacher['name'],
            'teacher_email': teacher.get('email'),
            'teacher_telegram_id': teacher.get('telegram_chat_id'),
            'date': date,
            'start_time': start,
            'end_time': end,
            'duration': duration,
            'fee': fee,
            'class_id': None
        }, source='web')

        return jsonify({'success': True, 'message': 'وانەکەت بە سەرکەوتوویی تۆمارکرا!'})
    return jsonify({'success': False, 'message': 'هەڵەیەک ڕوویدا'})

@app.route('/api/notifications')
@login_required
def get_notifications():
    t_id = session['teacher_id']
    notifications = DBManager.fetch_all(
        "SELECT * FROM notification_queue WHERE recipient_id=? ORDER BY created_at DESC LIMIT 10",
        (t_id,)
    )
    return jsonify({'notifications': notifications})

@app.route('/api/notifications/mark_read', methods=['POST'])
@login_required
def mark_notifications_read():
    t_id = session['teacher_id']
    DBManager.execute_query(
        "UPDATE notification_queue SET status='read' WHERE recipient_id=? AND status='unread'",
        (t_id,)
    )
    return jsonify({'success': True})

@app.route('/api/chat', methods=['POST'])
def api_chat():
    data = request.json
    user_msg = data.get('message', '')
    history = data.get('history', []) # Get chat history

    t_id = None
    teacher_context = "Guest"
    if 'teacher_id' in session:
        t_id = session['teacher_id']
        t = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (t_id,))
        if t:
            subject = t['subject'] if t['subject'] else "Undefined"
            teacher_context = f"Name: {t['name']} | Rate: {t['hourly_rate']} | Subject: {subject}"

    # Pass history to AI
    response = AIService.ask_gemini(user_msg, teacher_context, t_id, history)
    return jsonify({'response': response})

@app.route('/api/available-slots', methods=['POST'])
@login_required
def get_available_slots():
    """API بۆ وەرگرتنی کاتە بەتاڵەکان"""
    data = request.json
    date = data.get('date')

    if not date:
        return jsonify({'success': False, 'message': 'بەروار دیاری بکە'})

    try:
        slots = SchedulerService.get_available_slots(date)
        return jsonify({
            'success': True,
            'slots': slots,
            'opening_hour': config.OPENING_HOUR,
            'closing_hour': config.CLOSING_HOUR
        })
    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

# ═══════════════════════════════════════════════════════════════
# ADMIN API ROUTES
# ═══════════════════════════════════════════════════════════════

@app.route('/admin/api/add-teacher', methods=['POST'])
@admin_required
def admin_add_teacher():
    """زیادکردنی مامۆستایەکی نوێ"""
    try:
        data = request.json
        name = data.get('name')
        phone = data.get('phone')
        email = data.get('email')
        subject = data.get('subject', '')
        hourly_rate = int(data.get('hourly_rate', config.DEFAULT_HOURLY_RATE))
        pin = data.get('pin', '1234')

        if not name or not phone:
            return jsonify({'success': False, 'message': 'ناو و ژمارە پێویستن'})

        # هاش کردنی PIN
        pin_hash = bcrypt.hashpw(pin.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        # زیادکردن بۆ بنکەی داتا
        query = """
            INSERT INTO teachers (name, phone, email, subject, hourly_rate, pin_hash)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        success = DBManager.execute_query(query, (name, phone, email, subject, hourly_rate, pin_hash))

        if success:
            return jsonify({'success': True, 'message': 'مامۆستا بە سەرکەوتوویی زیادکرا'})
        else:
            return jsonify({'success': False, 'message': 'هەڵە لە زیادکردن'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/update-settings', methods=['POST'])
@admin_required
def admin_update_settings():
    """نوێکردنەوەی هەموو رێکخستنەکان"""
    try:
        data = request.json

        # Update all settings in database
        for key, value in data.items():
            DBManager.execute_query(
                "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
                (key, str(value))
            )

        # Also save to config file
        config.SettingsManager.save_settings(data)

        return jsonify({'success': True, 'message': 'رێکخستنەکان نوێکرانەوە'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/get-settings', methods=['GET'])
@admin_required
def admin_get_settings():
    """وەرگرتنی هەموو رێکخستنەکان"""
    try:
        settings = config.SettingsManager.get_all_settings()
        return jsonify({'success': True, 'settings': settings})
    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/add-class', methods=['POST'])
@admin_required
def admin_add_class():
    """تۆماری وانە بۆ مامۆستایەک لەلایەن بەڕێوەبەرەوە"""
    try:
        data = request.json
        teacher_id = data.get('teacher_id')
        date = data.get('date')
        start = data.get('start_time')
        end = data.get('end_time')

        # Get teacher info
        teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (teacher_id,))
        if not teacher:
            return jsonify({'success': False, 'message': 'مامۆستا نەدۆزرایەوە'})

        # Check conflict
        conflict = SchedulerService.check_conflict(teacher_id, date, start, end, check_global=True)
        if conflict['conflict']:
            return jsonify({'success': False, 'message': conflict['message']})

        # Calculate fee
        rate = teacher['hourly_rate']
        duration, fee = SchedulerService.calculate_fee(start, end, rate)

        # Insert class
        query = """INSERT INTO classes (teacher_id, date, start_time, end_time, duration_hours, fee, status, booked_by)
                   VALUES (?, ?, ?, ?, ?, ?, 'scheduled', 'admin')"""

        if DBManager.execute_query(query, (teacher_id, date, start, end, duration, fee)):
            # Send notifications
            NotificationService.send_booking_notifications({
                'teacher_id': teacher_id,
                'teacher_name': teacher['name'],
                'teacher_email': teacher.get('email'),
                'teacher_telegram_id': teacher.get('telegram_chat_id'),
                'date': date,
                'start_time': start,
                'end_time': end,
                'duration': duration,
                'fee': fee,
                'class_id': None
            }, source='admin_panel')

            return jsonify({'success': True, 'message': 'وانەکە تۆمارکرا'})
        else:
            return jsonify({'success': False, 'message': 'هەڵە لە تۆمارکردن'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/add-payment', methods=['POST'])
@admin_required
def admin_add_payment():
    """تۆماری پارەدان"""
    try:
        data = request.json
        teacher_id = data.get('teacher_id')
        amount = int(data.get('amount'))
        payment_method = data.get('payment_method', 'cash')
        notes = data.get('notes', '')

        teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id=?", (teacher_id,))
        if not teacher:
            return jsonify({'success': False, 'message': 'مامۆستا نەدۆزرایەوە'})

        # Insert payment
        query = """INSERT INTO payments (teacher_id, amount, payment_date, payment_method, notes)
                   VALUES (?, ?, DATE('now'), ?, ?)"""

        if DBManager.execute_query(query, (teacher_id, amount, payment_method, notes)):
            # Send notifications
            NotificationService.send_payment_notifications({
                'teacher_id': teacher_id,
                'teacher_name': teacher['name'],
                'teacher_email': teacher.get('email'),
                'teacher_telegram_id': teacher.get('telegram_chat_id'),
                'amount': amount
            })

            return jsonify({'success': True, 'message': 'پارەدان تۆمارکرا'})
        else:
            return jsonify({'success': False, 'message': 'هەڵە لە تۆمارکردن'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/get-teachers', methods=['GET'])
@admin_required
def admin_get_teachers():
    """وەرگرتنی لیستی مامۆستایان"""
    try:
        teachers = DBManager.fetch_all("SELECT * FROM teachers ORDER BY created_at DESC")
        return jsonify({'success': True, 'teachers': teachers})
    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/get-classes', methods=['POST'])
@admin_required
def admin_get_classes():
    """وەرگرتنی لیستی وانەکان"""
    try:
        data = request.json
        date = data.get('date')

        if date:
            classes = DBManager.fetch_all(
                """SELECT c.*, t.name as teacher_name
                   FROM classes c
                   JOIN teachers t ON c.teacher_id = t.id
                   WHERE c.date = ? AND c.status != 'cancelled'
                   ORDER BY c.start_time""",
                (date,)
            )
        else:
            classes = DBManager.fetch_all(
                """SELECT c.*, t.name as teacher_name
                   FROM classes c
                   JOIN teachers t ON c.teacher_id = t.id
                   WHERE c.status != 'cancelled'
                   ORDER BY c.date DESC, c.start_time
                   LIMIT 100""",
                ()
            )

        return jsonify({'success': True, 'classes': classes})
    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/get-debts', methods=['GET'])
@admin_required
def admin_get_debts():
    """وەرگرتنی لیستی قەرزەکان"""
    try:
        teachers = DBManager.fetch_all("SELECT * FROM teachers")
        debts = []

        for teacher in teachers:
            balance = FinanceService.get_teacher_balance(teacher['id'])
            if balance['debt'] > 0:
                debts.append({
                    'teacher_id': teacher['id'],
                    'teacher_name': teacher['name'],
                    'phone': teacher['phone'],
                    'email': teacher['email'],
                    'debt': balance['debt'],
                    'total_fees': balance['total_fees'],
                    'total_paid': balance['total_paid']
                })

        # Sort by debt amount (highest first)
        debts.sort(key=lambda x: x['debt'], reverse=True)

        return jsonify({'success': True, 'debts': debts})
    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/update-teacher', methods=['POST'])
@admin_required
def admin_update_teacher():
    """نوێکردنەوەی زانیاری مامۆستا"""
    try:
        data = request.json
        teacher_id = data.get('teacher_id')
        name = data.get('name')
        phone = data.get('phone')
        email = data.get('email')
        subject = data.get('subject')
        hourly_rate = data.get('hourly_rate')

        query = """UPDATE teachers
                   SET name = ?, phone = ?, email = ?, subject = ?, hourly_rate = ?
                   WHERE id = ?"""

        if DBManager.execute_query(query, (name, phone, email, subject, hourly_rate, teacher_id)):
            return jsonify({'success': True, 'message': 'زانیارییەکان نوێکرانەوە'})
        else:
            return jsonify({'success': False, 'message': 'هەڵە لە نوێکردنەوە'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/delete-teacher', methods=['POST'])
@admin_required
def admin_delete_teacher():
    """سڕینەوەی مامۆستا"""
    try:
        data = request.json
        teacher_id = data.get('teacher_id')

        # Check if teacher has classes
        classes = DBManager.fetch_all("SELECT * FROM classes WHERE teacher_id = ?", (teacher_id,))
        if classes:
            return jsonify({
                'success': False,
                'message': 'ناتوانی بسڕیتەوە، ئەم مامۆستایە وانەی هەیە. سەرەتا وانەکان بسڕەوە'
            })

        # Delete teacher
        if DBManager.execute_query("DELETE FROM teachers WHERE id = ?", (teacher_id,)):
            return jsonify({'success': True, 'message': 'مامۆستا سڕایەوە'})
        else:
            return jsonify({'success': False, 'message': 'هەڵە لە سڕینەوە'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

@app.route('/admin/api/stats', methods=['GET'])
@admin_required
def admin_get_stats():
    """وەرگرتنی ئاماری کامل"""
    try:
        stats = {
            'total_teachers': DBManager.fetch_one("SELECT COUNT(*) as count FROM teachers")['count'],
            'total_classes': DBManager.fetch_one("SELECT COUNT(*) as count FROM classes WHERE status='scheduled'")['count'],
            'total_revenue': DBManager.fetch_one("SELECT SUM(fee) as total FROM classes WHERE status='scheduled'")['total'] or 0,
            'total_paid': DBManager.fetch_one("SELECT SUM(amount) as total FROM payments")['total'] or 0,
        }
        stats['total_debt'] = stats['total_revenue'] - stats['total_paid']

        return jsonify({'success': True, 'stats': stats})
    except Exception as e:
        return jsonify({'success': False, 'message': f'هەڵە: {str(e)}'})

def run_web_server():
    print(f"🚀 Web Server Running on port {config.WEB_PORT}")
    serve(app, host=config.WEB_HOST, port=config.WEB_PORT, threads=6)
