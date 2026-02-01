# 🚀 API Documentation
## دۆکیومێنتی کامل بۆ API ەکان

---

## 📋 Table of Contents

1. [Authentication APIs](#authentication-apis)
2. [Admin Dashboard APIs](#admin-dashboard-apis)
3. [Teacher Management APIs](#teacher-management-apis)
4. [Class Management APIs](#class-management-apis)
5. [Payment Management APIs](#payment-management-apis)
6. [Settings Management APIs](#settings-management-apis)
7. [Statistics APIs](#statistics-apis)
8. [Notification System](#notification-system)

---

## 🔐 Authentication APIs

### 1. Admin Login
**Endpoint**: `POST /admin/login`

**Description**: Login as admin to access dashboard

**Request Body**:
```json
{
  "username": "admin",
  "password": "admin123"
}
```

**Success Response**:
```json
{
  "success": true,
  "redirect": "/admin/dashboard"
}
```

**Error Response**:
```json
{
  "success": false,
  "message": "ناوی بەکارهێنەر یان وشەی نهێنی هەڵەیە"
}
```

**Usage Example**:
```javascript
const response = await fetch('/admin/login', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        username: 'admin',
        password: 'admin123'
    })
});
```

---

### 2. Teacher Login
**Endpoint**: `POST /login`

**Description**: Login as teacher

**Request Body**:
```json
{
  "phone": "07701234567",
  "pin": "1234"
}
```

**Success Response**:
```json
{
  "success": true,
  "redirect": "/dashboard"
}
```

---

## 👑 Admin Dashboard APIs

### 1. Get Dashboard Data
**Endpoint**: `GET /admin/dashboard`

**Description**: Get admin dashboard with statistics

**Authentication**: Required (admin session)

**Response**:
```json
{
  "total_teachers": 15,
  "total_classes": 120,
  "total_revenue": 3500000,
  "total_debt": 450000,
  "recent_activities": [...]
}
```

---

## 👥 Teacher Management APIs

### 1. Add Teacher
**Endpoint**: `POST /admin/api/add-teacher`

**Description**: Add a new teacher to the system

**Authentication**: Required (admin session)

**Request Body**:
```json
{
  "name": "احمد محمد",
  "phone": "07701234567",
  "pin": "1234",
  "email": "ahmad@example.com",
  "subject": "ریاضیات",
  "hourly_rate": "30000"
}
```

**Success Response**:
```json
{
  "success": true,
  "message": "✅ مامۆستا بەسەرکەوتوویی زیادکرا",
  "teacher_id": 16
}
```

**Error Response**:
```json
{
  "success": false,
  "message": "❌ ژمارەی مۆبایل پێشتر بەکارهاتووە"
}
```

**Notes**:
- Phone number must be unique
- PIN code defaults to "1234" if not provided
- Hourly rate defaults to 25000 IQD if not provided
- Email and subject are optional

---

### 2. Get All Teachers
**Endpoint**: `GET /admin/api/get-teachers`

**Description**: Get list of all teachers

**Authentication**: Required (admin session)

**Success Response**:
```json
{
  "success": true,
  "teachers": [
    {
      "id": 1,
      "name": "احمد محمد",
      "phone": "07701234567",
      "email": "ahmad@example.com",
      "subject": "ریاضیات",
      "hourly_rate": 30000,
      "created_at": "2025-01-15 10:30:00"
    },
    ...
  ]
}
```

---

### 3. Update Teacher
**Endpoint**: `POST /admin/api/update-teacher`

**Description**: Update teacher information

**Authentication**: Required (admin session)

**Request Body**:
```json
{
  "teacher_id": 1,
  "name": "احمد محمد علی",
  "phone": "07701234567",
  "email": "ahmad.new@example.com",
  "subject": "فیزیا",
  "hourly_rate": "35000"
}
```

**Success Response**:
```json
{
  "success": true,
  "message": "✅ زانیاری مامۆستا نوێکرایەوە"
}
```

**Error Response**:
```json
{
  "success": false,
  "message": "❌ مامۆستا نەدۆزرایەوە"
}
```

---

### 4. Delete Teacher
**Endpoint**: `POST /admin/api/delete-teacher`

**Description**: Delete a teacher from the system

**Authentication**: Required (admin session)

**Request Body**:
```json
{
  "teacher_id": 5
}
```

**Success Response**:
```json
{
  "success": true,
  "message": "✅ مامۆستا سڕایەوە"
}
```

**Error Response**:
```json
{
  "success": false,
  "message": "❌ ناتوانرێت مامۆستا بسڕێتەوە، چونکە وانەی تۆمارکراوی هەیە"
}
```

**Notes**:
- Cannot delete teacher if they have any classes (past or future)
- This is a safety measure to preserve data integrity

---

## 📅 Class Management APIs

### 1. Add Class (Admin Booking)
**Endpoint**: `POST /admin/api/add-class`

**Description**: Admin books a class for a teacher

**Authentication**: Required (admin session)

**Request Body**:
```json
{
  "teacher_id": 1,
  "date": "2025-02-01",
  "start_time": "09:00",
  "end_time": "11:00"
}
```

**Success Response**:
```json
{
  "success": true,
  "message": "✅ وانە بەسەرکەوتوویی تۆمارکرا",
  "class_id": 121,
  "fee": 50000,
  "duration": 2
}
```

**Error Response - Time Conflict**:
```json
{
  "success": false,
  "message": "❌ ببورە، محمد احمد لەم کاتەدا وانەی هەیە"
}
```

**Error Response - Outside Hours**:
```json
{
  "success": false,
  "message": "❌ تۆمار تەنها لە نێوان 8:00 - 20:00 مومکینە"
}
```

**Notifications Sent**:
- ✅ Web notification to teacher
- ✅ Email to teacher (if email exists)
- ✅ Email to admin
- ✅ Telegram to teacher (if telegram_chat_id exists)

**Source**: `admin_panel`

---

### 2. Get Classes by Date
**Endpoint**: `GET /admin/api/get-classes?date=2025-02-01`

**Description**: Get all classes for a specific date

**Authentication**: Required (admin session)

**Query Parameters**:
- `date` (optional): Format YYYY-MM-DD. Defaults to today.

**Success Response**:
```json
{
  "success": true,
  "classes": [
    {
      "id": 121,
      "teacher_id": 1,
      "teacher_name": "احمد محمد",
      "date": "2025-02-01",
      "start_time": "09:00",
      "end_time": "11:00",
      "duration": 2,
      "fee": 50000,
      "status": "upcoming",
      "created_at": "2025-01-30 15:22:00"
    },
    ...
  ]
}
```

---

### 3. Teacher Book Class
**Endpoint**: `POST /book`

**Description**: Teacher books a class for themselves

**Authentication**: Required (teacher session)

**Request Body**:
```json
{
  "date": "2025-02-05",
  "start": "14:00",
  "end": "16:00"
}
```

**Success Response**:
```json
{
  "success": true,
  "message": "✅ وانەکە بەسەرکەوتوویی تۆمارکرا! نرخ: 50,000 دینار",
  "fee": 50000
}
```

**Notifications Sent**:
- ✅ Web notification to teacher
- ✅ Email to teacher (if email exists)
- ✅ Email to admin

**Source**: `web`

---

## 💰 Payment Management APIs

### 1. Add Payment
**Endpoint**: `POST /admin/api/add-payment`

**Description**: Record a payment from teacher

**Authentication**: Required (admin session)

**Request Body**:
```json
{
  "teacher_id": 1,
  "amount": 100000,
  "payment_method": "cash",
  "notes": "پارەدانی مانگی کانونی دووەم"
}
```

**Success Response**:
```json
{
  "success": true,
  "message": "✅ پارەدان بەسەرکەوتوویی تۆمارکرا",
  "payment_id": 45,
  "new_balance": -150000
}
```

**Error Response**:
```json
{
  "success": false,
  "message": "❌ مامۆستا نەدۆزرایەوە"
}
```

**Notifications Sent**:
- ✅ Web notification to teacher
- ✅ Email to teacher (if email exists)
- ✅ Email to admin with payment receipt
- ✅ Telegram to teacher (if telegram_chat_id exists)

**Source**: `admin_panel`

**Payment Methods**:
- `cash` - کاش
- `bank_transfer` - گواستنەوەی بانکی
- `card` - کارت

---

### 2. Get Teacher Debts
**Endpoint**: `GET /admin/api/get-debts`

**Description**: Get list of all teachers with debts, sorted by amount

**Authentication**: Required (admin session)

**Success Response**:
```json
{
  "success": true,
  "debts": [
    {
      "teacher_id": 3,
      "teacher_name": "کریم سعید",
      "phone": "07703333333",
      "email": "karim@example.com",
      "total_revenue": 500000,
      "total_paid": 200000,
      "debt": 300000
    },
    {
      "teacher_id": 1,
      "teacher_name": "احمد محمد",
      "phone": "07701234567",
      "email": "ahmad@example.com",
      "total_revenue": 350000,
      "total_paid": 200000,
      "debt": 150000
    },
    ...
  ]
}
```

**Notes**:
- Only returns teachers with debt > 0
- Sorted by debt amount (highest first)
- Includes contact information for follow-up

---

## ⚙️ Settings Management APIs

### 1. Get Settings
**Endpoint**: `GET /admin/api/get-settings`

**Description**: Get all configurable settings

**Authentication**: Required (admin session)

**Success Response**:
```json
{
  "success": true,
  "settings": {
    "DEFAULT_HOURLY_RATE": 25000,
    "OPENING_HOUR": 8,
    "CLOSING_HOUR": 20,
    "DEBT_THRESHOLD": 30000,
    "REMINDER_INTERVAL_DAYS": 7,
    "REMINDER_ENABLED": true,
    "ENABLE_EMAIL_NOTIFICATIONS": true,
    "ENABLE_TELEGRAM_NOTIFICATIONS": true,
    "ENABLE_WEB_NOTIFICATIONS": true,
    "EMAIL_ADDRESS": "kurdistanstudio1@gmail.com",
    "ADMIN_EMAIL": "kurdistanstudio1@gmail.com",
    "BOT_TOKEN": "8439037559:AAFOHOGR5CFUg8g2xEXMjqiF0LGDW0SpqFQ",
    "GEMINI_API_KEY": "AIzaSyCkNGdEo39lYk_nqYxxUdF7wNaSQJYi4a8",
    "AUTO_BACKUP_ENABLED": true,
    "BACKUP_INTERVAL_HOURS": 24,
    "MAX_BACKUPS": 7
  }
}
```

---

### 2. Update Settings
**Endpoint**: `POST /admin/api/update-settings`

**Description**: Update system settings

**Authentication**: Required (admin session)

**Request Body**:
```json
{
  "DEFAULT_HOURLY_RATE": 28000,
  "DEBT_THRESHOLD": 35000,
  "REMINDER_INTERVAL_DAYS": 5,
  "REMINDER_ENABLED": true,
  "OPENING_HOUR": 9,
  "CLOSING_HOUR": 21
}
```

**Success Response**:
```json
{
  "success": true,
  "message": "✅ رێکخستنەکان پاشەکەوت کران"
}
```

**Notes**:
- Settings are saved to both database and JSON file (data/settings.json)
- Changes take effect immediately
- Used by `config.SettingsManager` class

**Configurable Settings**:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| `DEFAULT_HOURLY_RATE` | Integer | 25000 | نرخی کاتژمێر بە دینار |
| `OPENING_HOUR` | Integer | 8 | کاتی کردنەوە (8am) |
| `CLOSING_HOUR` | Integer | 20 | کاتی داخستن (8pm) |
| `DEBT_THRESHOLD` | Integer | 30000 | سنووری قەرز بۆ ئاگەدارکردنەوە |
| `REMINDER_INTERVAL_DAYS` | Integer | 7 | ماوەی نێوان ئاگەدارکردنەوەکان |
| `REMINDER_ENABLED` | Boolean | true | چالاککردنی سیستەمی یادەوەری |
| `ENABLE_EMAIL_NOTIFICATIONS` | Boolean | true | ئاگەدارکردنەوە بە ئیمەیڵ |
| `ENABLE_TELEGRAM_NOTIFICATIONS` | Boolean | true | ئاگەدارکردنەوە بە تێلێگرام |
| `ENABLE_WEB_NOTIFICATIONS` | Boolean | true | ئاگەدارکردنەوە لە وێبسایت |
| `AUTO_BACKUP_ENABLED` | Boolean | true | خۆکارکردنی باکئەپ |
| `BACKUP_INTERVAL_HOURS` | Integer | 24 | ماوەی نێوان باکئەپەکان |
| `MAX_BACKUPS` | Integer | 7 | ژمارەی باکئەپە پاشەکەوتکراوەکان |

---

## 📊 Statistics APIs

### 1. Get Complete Statistics
**Endpoint**: `GET /admin/api/stats`

**Description**: Get comprehensive system statistics

**Authentication**: Required (admin session)

**Success Response**:
```json
{
  "success": true,
  "stats": {
    "total_teachers": 15,
    "total_classes": 120,
    "total_revenue": 3500000,
    "total_paid": 3050000,
    "total_debt": 450000,
    "classes_today": 5,
    "classes_this_week": 28,
    "classes_this_month": 98,
    "revenue_this_month": 2450000,
    "top_teachers": [
      {
        "name": "احمد محمد",
        "classes_count": 25,
        "total_revenue": 625000
      },
      ...
    ]
  }
}
```

---

## 🔔 Notification System

### Overview

The notification system (`NotificationService`) sends notifications through multiple channels:

1. **Web Notifications** - Stored in database, shown on teacher dashboard
2. **Email to Teacher** - HTML formatted email with Kurdish content
3. **Email to Admin** - For administrative awareness
4. **Telegram** - Direct message to teacher's Telegram (if connected)

### Notification Scenarios

#### Scenario 1: Teacher Books on Website
```python
NotificationService.send_booking_notifications({
    'teacher_id': 1,
    'teacher_name': 'احمد محمد',
    'teacher_email': 'ahmad@example.com',
    'teacher_telegram_id': 123456789,
    'date': '2025-02-01',
    'start_time': '09:00',
    'end_time': '11:00',
    'duration': 2,
    'fee': 50000,
    'class_id': 121
}, source='web')
```

**Notifications Sent**:
- ✅ Web notification
- ✅ Email to teacher
- ✅ Email to admin
- ❌ Telegram (not sent, teacher already on website)

---

#### Scenario 2: Teacher Books via AI Chat
```python
NotificationService.send_booking_notifications({
    # ... same data ...
}, source='ai_chat')
```

**Notifications Sent**:
- ✅ Web notification
- ✅ Email to teacher
- ✅ Email to admin
- ✅ Telegram to teacher

---

#### Scenario 3: Teacher Books via Telegram Bot
```python
NotificationService.send_booking_notifications({
    # ... same data ...
}, source='telegram_bot')
```

**Notifications Sent**:
- ✅ Web notification
- ✅ Email to teacher
- ✅ Email to admin
- ❌ Telegram (not sent, teacher already in bot)

---

#### Scenario 4: Admin Books via Admin Panel
```python
NotificationService.send_booking_notifications({
    # ... same data ...
}, source='admin_panel')
```

**Notifications Sent**:
- ✅ Web notification
- ✅ Email to teacher
- ✅ Email to admin
- ✅ Telegram to teacher

---

### Cancellation Notifications

```python
NotificationService.send_cancellation_notifications({
    'teacher_id': 1,
    'teacher_name': 'احمد محمد',
    'teacher_email': 'ahmad@example.com',
    'teacher_telegram_id': 123456789,
    'date': '2025-02-01',
    'start_time': '09:00',
    'end_time': '11:00',
    'class_id': 121
}, source='web')
```

**Notifications Sent**:
- ✅ Web notification
- ✅ Email to teacher
- ✅ Email to admin
- ✅ Telegram to teacher (if source != 'telegram_bot')

---

### Payment Notifications

```python
NotificationService.send_payment_notifications({
    'teacher_id': 1,
    'teacher_name': 'احمد محمد',
    'teacher_email': 'ahmad@example.com',
    'teacher_telegram_id': 123456789,
    'amount': 100000,
    'payment_method': 'cash',
    'new_balance': -150000,
    'payment_id': 45
}, source='admin_panel')
```

**Notifications Sent**:
- ✅ Web notification
- ✅ Email to teacher (with receipt)
- ✅ Email to admin (with receipt)
- ✅ Telegram to teacher

---

## 🎨 Email Templates

### Booking Confirmation Email

```html
<div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 40px;">
  <div style="background: white; border-radius: 15px; padding: 30px;">
    <h1 style="color: #667eea;">✅ وانەکە تۆمارکرا</h1>

    <div style="background: #f8f9fa; padding: 20px; border-radius: 10px;">
      <p><strong>📅 بەروار:</strong> 2025-02-01</p>
      <p><strong>⏰ کات:</strong> 09:00 - 11:00</p>
      <p><strong>⏱️ ماوە:</strong> 2 کاتژمێر</p>
      <p><strong>💰 نرخ:</strong> 50,000 دینار</p>
    </div>

    <p style="color: #666;">سوپاس بۆ بەکارهێنانی سیستەمەکەمان!</p>
  </div>
</div>
```

---

## 🔒 Security & Authentication

### Admin Authentication

All admin API routes require authentication:

```python
@admin_required
def admin_api():
    # ... code ...
```

**How it works**:
1. Admin logs in via `/admin/login`
2. Session stores `admin_id` and `admin_name`
3. `@admin_required` decorator checks session
4. If not authenticated, returns 401 Unauthorized

### Teacher Authentication

Teacher routes require teacher authentication:

```python
@login_required
def teacher_dashboard():
    # ... code ...
```

**How it works**:
1. Teacher logs in via `/login`
2. Session stores `teacher_id`
3. `@login_required` decorator checks session
4. If not authenticated, redirects to login

---

## 📝 Error Handling

### Standard Error Response Format

```json
{
  "success": false,
  "message": "Error description in Kurdish"
}
```

### Common Error Messages

| Code | Message | Meaning |
|------|---------|---------|
| 400 | پڕکردنەوەی هەموو خانەکان پێویستە | Missing required fields |
| 401 | تکایە سەرەتا بچۆرە ژوورەوە | Not authenticated |
| 403 | دەستپێگەیشتن ڕەتکرایەوە | Forbidden |
| 404 | نەدۆزرایەوە | Not found |
| 409 | دووبارەیە | Duplicate entry |
| 500 | هەڵەیەکی سیستەم ڕوویدا | Server error |

---

## 🚀 Usage Examples

### JavaScript Fetch Examples

#### Add Teacher
```javascript
async function addTeacher(teacherData) {
    const response = await fetch('/admin/api/add-teacher', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(teacherData)
    });

    const result = await response.json();
    if (result.success) {
        console.log('✅ Teacher added:', result.teacher_id);
    } else {
        console.error('❌ Error:', result.message);
    }
}
```

#### Update Settings
```javascript
async function updateSettings(settings) {
    const response = await fetch('/admin/api/update-settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(settings)
    });

    const result = await response.json();
    if (result.success) {
        alert('✅ ' + result.message);
    }
}
```

#### Get Statistics
```javascript
async function loadStats() {
    const response = await fetch('/admin/api/stats');
    const data = await response.json();

    if (data.success) {
        document.getElementById('totalTeachers').textContent = data.stats.total_teachers;
        document.getElementById('totalRevenue').textContent = data.stats.total_revenue.toLocaleString();
        // ... update UI ...
    }
}
```

---

## 📋 Rate Limiting

Currently, no rate limiting is implemented. Consider adding rate limiting for production:

```python
from flask_limiter import Limiter

limiter = Limiter(app, key_func=get_remote_address)

@app.route('/admin/api/add-teacher', methods=['POST'])
@limiter.limit("10 per minute")
@admin_required
def admin_add_teacher():
    # ... code ...
```

---

## 🎯 Best Practices

### 1. Always Check Success Status
```javascript
const result = await response.json();
if (result.success) {
    // Handle success
} else {
    // Handle error
    alert(result.message);
}
```

### 2. Validate Data Before Sending
```javascript
if (!teacherData.name || !teacherData.phone) {
    alert('❌ پڕکردنەوەی ناو و ژمارەی مۆبایل پێویستە');
    return;
}
```

### 3. Handle Network Errors
```javascript
try {
    const response = await fetch('/admin/api/add-teacher', {...});
    const result = await response.json();
} catch (error) {
    console.error('Network error:', error);
    alert('❌ هەڵەیەکی پەیوەندی ڕوویدا');
}
```

---

## 🔄 Integration Points

### With PyQt6 GUI

The PyQt6 GUI should use these same API endpoints:

```python
import requests

class AdminAPI:
    BASE_URL = "http://localhost:5000"

    def add_teacher(self, teacher_data):
        response = requests.post(
            f"{self.BASE_URL}/admin/api/add-teacher",
            json=teacher_data,
            cookies=self.session_cookies
        )
        return response.json()

    def get_statistics(self):
        response = requests.get(
            f"{self.BASE_URL}/admin/api/stats",
            cookies=self.session_cookies
        )
        return response.json()
```

---

## 📚 API Reference Summary

| Endpoint | Method | Auth | Description |
|----------|--------|------|-------------|
| `/admin/login` | POST | ❌ | Admin login |
| `/admin/dashboard` | GET | ✅ Admin | Dashboard page |
| `/admin/api/add-teacher` | POST | ✅ Admin | Add teacher |
| `/admin/api/get-teachers` | GET | ✅ Admin | Get all teachers |
| `/admin/api/update-teacher` | POST | ✅ Admin | Update teacher |
| `/admin/api/delete-teacher` | POST | ✅ Admin | Delete teacher |
| `/admin/api/add-class` | POST | ✅ Admin | Book class |
| `/admin/api/get-classes` | GET | ✅ Admin | Get classes by date |
| `/admin/api/add-payment` | POST | ✅ Admin | Record payment |
| `/admin/api/get-debts` | GET | ✅ Admin | Get debt list |
| `/admin/api/get-settings` | GET | ✅ Admin | Get settings |
| `/admin/api/update-settings` | POST | ✅ Admin | Update settings |
| `/admin/api/stats` | GET | ✅ Admin | Get statistics |
| `/login` | POST | ❌ | Teacher login |
| `/dashboard` | GET | ✅ Teacher | Teacher dashboard |
| `/book` | POST | ✅ Teacher | Book class |

---

## 🎉 Conclusion

You now have a **complete, professional API** that:

✅ Handles all admin operations
✅ Manages teachers, classes, payments
✅ Sends multi-channel notifications
✅ Provides comprehensive statistics
✅ Supports both web and desktop clients
✅ Includes security and authentication
✅ Has beautiful Kurdish UI/UX

**For Support**: @surabo2

**Made with ❤️ for Kurdistan Studio**
