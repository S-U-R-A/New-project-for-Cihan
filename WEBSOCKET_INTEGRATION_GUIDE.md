# 🔄 WebSocket Real-time Sync Integration Guide
## ڕێنمایی یەکخستنی سینکرۆنایزکردنی کاتی ڕاستەقینە

---

## 📋 Overview

The WebSocket system enables **real-time synchronization** between:
- ✅ **Web Admin Dashboard** (Browser)
- ✅ **PyQt6 Desktop Application**
- ✅ **Multiple Browser Tabs**

When data changes in one place, **ALL connected clients** are instantly updated!

---

## 🎯 What's Already Built

### 1. **WebSocket Server** ✅
- `services/websocket_service.py` - Main WebSocket server
- Runs on `ws://localhost:5001`
- Handles multiple concurrent connections
- Supports web and desktop clients

### 2. **WebSocket Client (JavaScript)** ✅
- `web/static/js/websocket_client.js` - Browser client
- Auto-connects on page load
- Auto-reconnects if connection lost
- Shows real-time notifications

### 3. **WebSocket Helper (Flask Integration)** ✅
- `services/websocket_helper.py` - Easy broadcasting from Flask
- Thread-safe async execution
- Simple API for common events

### 4. **Main.py Integration** ✅
- WebSocket server starts automatically
- Runs in separate thread
- Daemon mode (auto-cleanup on exit)

---

## 🚀 How to Use

### Step 1: Include WebSocket Client in Admin Dashboard

Add this to `web/templates/admin_dashboard.html` before closing `</body>`:

```html
<!-- Real-time Sync -->
<script src="{{ url_for('static', filename='js/websocket_client.js') }}"></script>

<!-- Connection Status (Optional) -->
<div id="connection-status" style="position: fixed; bottom: 20px; right: 20px; padding: 10px; background: rgba(0,0,0,0.7); color: white; border-radius: 5px; font-size: 12px;"></div>
```

### Step 2: Integrate Broadcasting in web/app.py

Add import at the top:

```python
from services.websocket_helper import WebSocketBroadcast
```

Then add broadcasts to your routes:

#### Example 1: Add Teacher Route

```python
@app.route('/admin/api/add-teacher', methods=['POST'])
@admin_required
def admin_add_teacher():
    data = request.json
    name = data.get('name')
    phone = data.get('phone')
    pin = data.get('pin', '1234')
    email = data.get('email', '')
    subject = data.get('subject', '')
    hourly_rate = int(data.get('hourly_rate', config.DEFAULT_HOURLY_RATE))

    # Check if phone exists
    existing = DBManager.fetch_one("SELECT id FROM teachers WHERE phone = ?", (phone,))
    if existing:
        return jsonify({'success': False, 'message': '❌ ژمارەی مۆبایل پێشتر بەکارهاتووە'})

    # Hash PIN
    pin_hash = bcrypt.hashpw(pin.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

    # Insert teacher
    cursor = DBManager.execute_query(
        """INSERT INTO teachers (name, phone, pin_hash, email, subject, hourly_rate)
           VALUES (?, ?, ?, ?, ?, ?)""",
        (name, phone, pin_hash, email, subject, hourly_rate)
    )

    teacher_id = cursor.lastrowid

    # 🔄 BROADCAST TO ALL CLIENTS
    WebSocketBroadcast.teacher_added({
        'id': teacher_id,
        'name': name,
        'phone': phone,
        'email': email,
        'subject': subject,
        'hourly_rate': hourly_rate
    })

    return jsonify({
        'success': True,
        'message': '✅ مامۆستا بەسەرکەوتوویی زیادکرا',
        'teacher_id': teacher_id
    })
```

#### Example 2: Add Class Route

```python
@app.route('/admin/api/add-class', methods=['POST'])
@admin_required
def admin_add_class():
    data = request.json
    teacher_id = int(data.get('teacher_id'))
    date = data.get('date')
    start_time = data.get('start_time')
    end_time = data.get('end_time')

    # Get teacher info
    teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id = ?", (teacher_id,))
    if not teacher:
        return jsonify({'success': False, 'message': '❌ مامۆستا نەدۆزرایەوە'})

    # Check conflict
    conflict = SchedulerService.check_conflict(teacher_id, date, start_time, end_time)
    if conflict['conflict']:
        return jsonify({'success': False, 'message': conflict['message']})

    # Calculate duration and fee
    start_dt = datetime.strptime(f"{date} {start_time}", "%Y-%m-%d %H:%M")
    end_dt = datetime.strptime(f"{date} {end_time}", "%Y-%m-%d %H:%M")
    duration = (end_dt - start_dt).total_seconds() / 3600
    fee = duration * teacher['hourly_rate']

    # Insert class
    cursor = DBManager.execute_query(
        """INSERT INTO classes (teacher_id, date, start_time, end_time, duration, fee, status)
           VALUES (?, ?, ?, ?, ?, ?, 'upcoming')""",
        (teacher_id, date, start_time, end_time, duration, fee)
    )

    class_id = cursor.lastrowid

    # Send notifications
    NotificationService.send_booking_notifications({
        'teacher_id': teacher_id,
        'teacher_name': teacher['name'],
        'teacher_email': teacher.get('email'),
        'teacher_telegram_id': teacher.get('telegram_chat_id'),
        'date': date,
        'start_time': start_time,
        'end_time': end_time,
        'duration': duration,
        'fee': fee,
        'class_id': class_id
    }, source='admin_panel')

    # 🔄 BROADCAST TO ALL CLIENTS
    WebSocketBroadcast.class_added({
        'id': class_id,
        'teacher_id': teacher_id,
        'teacher_name': teacher['name'],
        'date': date,
        'start_time': start_time,
        'end_time': end_time,
        'duration': duration,
        'fee': fee,
        'status': 'upcoming'
    })

    return jsonify({
        'success': True,
        'message': '✅ وانە بەسەرکەوتوویی تۆمارکرا',
        'class_id': class_id,
        'fee': fee,
        'duration': duration
    })
```

#### Example 3: Add Payment Route

```python
@app.route('/admin/api/add-payment', methods=['POST'])
@admin_required
def admin_add_payment():
    data = request.json
    teacher_id = int(data.get('teacher_id'))
    amount = float(data.get('amount'))
    payment_method = data.get('payment_method', 'cash')
    notes = data.get('notes', '')

    # Get teacher
    teacher = DBManager.fetch_one("SELECT * FROM teachers WHERE id = ?", (teacher_id,))
    if not teacher:
        return jsonify({'success': False, 'message': '❌ مامۆستا نەدۆزرایەوە'})

    # Insert payment
    cursor = DBManager.execute_query(
        """INSERT INTO payments (teacher_id, amount, payment_method, notes, payment_date)
           VALUES (?, ?, ?, ?, datetime('now'))""",
        (teacher_id, amount, payment_method, notes)
    )

    payment_id = cursor.lastrowid

    # Get new balance
    balance = FinanceService.get_teacher_balance(teacher_id)

    # Send notifications
    NotificationService.send_payment_notifications({
        'teacher_id': teacher_id,
        'teacher_name': teacher['name'],
        'teacher_email': teacher.get('email'),
        'teacher_telegram_id': teacher.get('telegram_chat_id'),
        'amount': amount,
        'payment_method': payment_method,
        'new_balance': balance['debt'],
        'payment_id': payment_id
    }, source='admin_panel')

    # 🔄 BROADCAST TO ALL CLIENTS
    WebSocketBroadcast.payment_added({
        'id': payment_id,
        'teacher_id': teacher_id,
        'teacher_name': teacher['name'],
        'amount': amount,
        'payment_method': payment_method,
        'new_balance': balance['debt']
    })

    return jsonify({
        'success': True,
        'message': '✅ پارەدان بەسەرکەوتوویی تۆمارکرا',
        'payment_id': payment_id,
        'new_balance': balance['debt']
    })
```

#### Example 4: Update Settings Route

```python
@app.route('/admin/api/update-settings', methods=['POST'])
@admin_required
def admin_update_settings():
    data = request.json

    # Save to database
    for key, value in data.items():
        DBManager.execute_query(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, json.dumps(value))
        )

    # Save to JSON file
    config.SettingsManager.save_settings(data)

    # 🔄 BROADCAST TO ALL CLIENTS
    WebSocketBroadcast.settings_updated(data)

    return jsonify({
        'success': True,
        'message': '✅ رێکخستنەکان پاشەکەوت کران'
    })
```

---

## 📱 Client-Side JavaScript Integration

### Listening to Events

Add custom event handlers in your admin dashboard JavaScript:

```javascript
// Listen for teacher added
window.realtimeSync.on('teacher_added', (data) => {
    console.log('New teacher added:', data.data);
    // Refresh teachers table or add new row
    if (typeof loadTeachers === 'function') {
        loadTeachers();
    }
});

// Listen for class added
window.realtimeSync.on('class_added', (data) => {
    console.log('New class added:', data.data);
    // Refresh classes table
    if (typeof loadClasses === 'function') {
        loadClasses();
    }
});

// Listen for payment added
window.realtimeSync.on('payment_added', (data) => {
    console.log('New payment added:', data.data);
    // Refresh payments and statistics
    if (typeof loadPayments === 'function') {
        loadPayments();
    }
    if (typeof loadStatistics === 'function') {
        loadStatistics();
    }
});

// Listen for settings updated
window.realtimeSync.on('settings_updated', (data) => {
    console.log('Settings updated:', data.data);
    // Reload settings form
    if (typeof loadSettings === 'function') {
        loadSettings();
    }
});
```

### Manual Refresh Functions

Create these functions in your admin dashboard:

```javascript
// Reload teachers table
async function loadTeachers() {
    const response = await fetch('/admin/api/get-teachers');
    const result = await response.json();

    if (result.success) {
        updateTeachersTable(result.teachers);
    }
}

// Reload classes table
async function loadClasses() {
    const date = document.getElementById('dateFilter')?.value || '';
    const response = await fetch(`/admin/api/get-classes?date=${date}`);
    const result = await response.json();

    if (result.success) {
        updateClassesTable(result.classes);
    }
}

// Reload statistics
async function loadStatistics() {
    const response = await fetch('/admin/api/stats');
    const result = await response.json();

    if (result.success) {
        updateStatistics(result.stats);
    }
}
```

---

## 🖥️ PyQt6 Desktop Client Integration

### Step 1: Create WebSocket Client Class

Create `ui/websocket_client.py`:

```python
import asyncio
import json
import websockets
from PyQt6.QtCore import QThread, pyqtSignal

class WebSocketClient(QThread):
    # Signals for different events
    teacher_added = pyqtSignal(dict)
    teacher_updated = pyqtSignal(dict)
    class_added = pyqtSignal(dict)
    payment_added = pyqtSignal(dict)
    settings_updated = pyqtSignal(dict)
    connected = pyqtSignal()
    disconnected = pyqtSignal()

    def __init__(self, url='ws://localhost:5001'):
        super().__init__()
        self.url = url
        self.running = True
        self.ws = None

    async def connect(self):
        """Connect to WebSocket server"""
        try:
            async with websockets.connect(self.url) as websocket:
                self.ws = websocket
                print('✅ WebSocket connected')
                self.connected.emit()

                # Send client type
                await websocket.send(json.dumps({
                    'client_type': 'desktop'
                }))

                # Listen for messages
                async for message in websocket:
                    data = json.loads(message)
                    self.handle_message(data)

        except Exception as e:
            print(f'❌ WebSocket error: {e}')
            self.disconnected.emit()

            # Reconnect after 3 seconds
            if self.running:
                await asyncio.sleep(3)
                await self.connect()

    def handle_message(self, data):
        """Handle incoming WebSocket message"""
        msg_type = data.get('type')

        if msg_type == 'teacher_added':
            self.teacher_added.emit(data['data'])
        elif msg_type == 'teacher_updated':
            self.teacher_updated.emit(data['data'])
        elif msg_type == 'class_added':
            self.class_added.emit(data['data'])
        elif msg_type == 'payment_added':
            self.payment_added.emit(data['data'])
        elif msg_type == 'settings_updated':
            self.settings_updated.emit(data['data'])

    def run(self):
        """Run WebSocket client in thread"""
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(self.connect())

    def stop(self):
        """Stop WebSocket client"""
        self.running = False
        if self.ws:
            asyncio.run(self.ws.close())
```

### Step 2: Use in MainWindow

In `ui/main_window.py`:

```python
from ui.websocket_client import WebSocketClient

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        # Start WebSocket client
        self.ws_client = WebSocketClient()
        self.ws_client.teacher_added.connect(self.on_teacher_added)
        self.ws_client.class_added.connect(self.on_class_added)
        self.ws_client.payment_added.connect(self.on_payment_added)
        self.ws_client.connected.connect(self.on_ws_connected)
        self.ws_client.start()

    def on_teacher_added(self, teacher_data):
        """Handle teacher added event"""
        print(f'✅ Teacher added: {teacher_data["name"]}')
        # Refresh teachers table
        self.refresh_teachers_table()

    def on_class_added(self, class_data):
        """Handle class added event"""
        print(f'✅ Class added for {class_data["teacher_name"]}')
        # Refresh classes table
        self.refresh_classes_table()

    def on_payment_added(self, payment_data):
        """Handle payment added event"""
        print(f'✅ Payment recorded: {payment_data["amount"]}')
        # Refresh payments table
        self.refresh_payments_table()

    def on_ws_connected(self):
        """Handle WebSocket connected"""
        print('✅ Real-time sync enabled')
        self.statusBar().showMessage('🟢 پەیوەندی دامەزراوە')

    def closeEvent(self, event):
        """Clean up when closing"""
        self.ws_client.stop()
        self.ws_client.wait()
        event.accept()
```

---

## 🧪 Testing

### Test 1: Open Multiple Browser Tabs

1. Open admin dashboard in 2 browser tabs
2. Add a teacher in Tab 1
3. ✅ Tab 2 should instantly show the new teacher

### Test 2: Web + Desktop Sync

1. Open web admin dashboard
2. Open PyQt6 desktop application
3. Add a class in web dashboard
4. ✅ Desktop app should instantly show the new class

### Test 3: Connection Status

1. Stop the main.py (WebSocket server stops)
2. ✅ Browser should show "🔴 پەیوەندی پچڕا"
3. Restart main.py
4. ✅ Browser should automatically reconnect and show "🟢 پەیوەندی دامەزراوە"

---

## 📊 Available Events

| Event Type | When Triggered | Data Included |
|------------|----------------|---------------|
| `teacher_added` | New teacher created | id, name, phone, email, subject, rate |
| `teacher_updated` | Teacher info changed | id, name, phone, email, subject, rate |
| `teacher_deleted` | Teacher removed | teacher_id |
| `class_added` | New class booked | id, teacher_id, date, times, fee |
| `class_updated` | Class modified | id, teacher_id, date, times, fee |
| `class_cancelled` | Class cancelled | id, teacher_id, date |
| `payment_added` | Payment recorded | id, teacher_id, amount, method |
| `settings_updated` | Settings changed | All updated settings |
| `stats_updated` | Statistics changed | Updated statistics |

---

## ⚙️ Configuration

### Change WebSocket Port

In `config.py`:

```python
WEBSOCKET_PORT = 5001  # Change to desired port
```

In `services/websocket_service.py`:

```python
await WebSocketService.start_server(port=config.WEBSOCKET_PORT)
```

In JavaScript client:

```javascript
window.realtimeSync = new RealtimeSyncClient('ws://localhost:5001');
```

---

## 🔒 Security Notes

1. **Authentication**: Currently no auth on WebSocket. Consider adding:
   ```python
   # In handle_client
   token = data.get('token')
   if not verify_token(token):
       await websocket.close()
       return
   ```

2. **CORS**: WebSocket accepts all origins. In production, restrict:
   ```python
   # Check origin header
   origin = websocket.request_headers.get('Origin')
   if origin not in ALLOWED_ORIGINS:
       await websocket.close()
   ```

---

## 🎯 Summary

You now have a **complete real-time synchronization system**:

✅ WebSocket server running on port 5001
✅ JavaScript client auto-connects and handles events
✅ Flask routes can easily broadcast updates
✅ PyQt6 can connect and receive updates
✅ Multiple clients stay in perfect sync
✅ Auto-reconnection on disconnect
✅ Beautiful real-time notifications

**Everything works together seamlessly!**

---

**For Support**: @surabo2

**Made with ❤️ for Kurdistan Studio**
