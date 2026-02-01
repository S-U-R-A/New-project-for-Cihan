# 🎨 PyQt6 Modern Design Guide
## ڕێنمایی دیزاینی مۆدێرنی PyQt6

---

## ✨ Overview

تازە دیزاینێکی **نایاب و جوان** بۆ بەرنامەی PyQt6 دروستکرا کە **وەک وێبسایتەکە** دەچێت!

---

## 🎯 تایبەتمەندییە سەرەکییەکان

### 1️⃣ **Purple Gradient Background** 💜
- ڕەنگی پەرپل gradient وەک وێبسایتەکە
- گەورە لە `#667eea` بۆ `#764ba2`
- جوان و پرۆفیشناڵ

### 2️⃣ **Glass-morphism Effects** 🔮
- کارتە شووشەییەکان (frosted glass)
- `background: rgba(255, 255, 255, 0.1)`
- `border: 1px solid rgba(255, 255, 255, 0.2)`
- Blur effects

### 3️⃣ **Sidebar Navigation** 📌
- سایدبار لە لای چەپ
- 6 بەش:
  - 📊 داشبۆرد
  - 👥 مامۆستایان
  - 📅 وانەکان
  - 💰 پارەدان
  - ⚙️ رێکخستنەکان
  - 📈 ڕاپۆرتەکان

### 4️⃣ **Beautiful Stat Cards** 📊
- 4 کارتی ئاماری جوان
- Hover effects
- Glass-morphism design
- Real-time updates

### 5️⃣ **Real-time Sync (WebSocket)** 🔄
- پەیوەندی بە WebSocket server
- سینکرۆنایزکردنی کاتی ڕاستەقینە
- ئاگەدارکردنەوەی یەکسەر
- Connection status indicator

---

## 📁 فایلە نوێیەکان

```
✅ ui/websocket_client.py      - WebSocket client بۆ PyQt6
✅ ui/modern_main_window.py    - داشبۆردی مۆدێرن
```

---

## 🚀 چۆن بەکاری بهێنی؟

### هەنگاو 1: main.py نوێبکەرەوە

لە فایلی `main.py`:

```python
# کۆنەکە:
from ui.main_window import MainWindow

# نوێیەکە:
from ui.modern_main_window import ModernMainWindow

# لە main() function:
window = ModernMainWindow(bot_queue, public_url=public_url)
```

### هەنگاو 2: سیستەمەکە بکەرەوە

```bash
python main.py
```

### هەنگاو 3: چێژ لە دیزاینی نوێ ببینە! 🎉

---

## 🎨 تایبەتمەندییە دیزاینەکان

### GradientWidget
```python
class GradientWidget(QWidget):
    """Widget with purple gradient background"""

    def paintEvent(self, event):
        painter = QPainter(self)
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor("#667eea"))
        gradient.setColorAt(1, QColor("#764ba2"))
        painter.fillRect(self.rect(), gradient)
```

### StatCard
```python
class StatCard(QFrame):
    """Beautiful stat card with glass-morphism effect"""

    # Features:
    - Icon with color
    - Title
    - Value (auto-updating)
    - Hover effect
    - Glass-morphism background
```

### SidebarButton
```python
class SidebarButton(QPushButton):
    """Sidebar navigation button"""

    # Features:
    - Checkable (toggle state)
    - Hover effect
    - Active state with green border
    - RTL text alignment
```

---

## 🔄 WebSocket Integration

### WebSocketClient بۆ PyQt6

```python
from ui.websocket_client import WebSocketClient

# Create client
self.ws_client = WebSocketClient(url='ws://localhost:5001')

# Connect signals
self.ws_client.connected.connect(self.on_ws_connected)
self.ws_client.teacher_added.connect(self.on_teacher_added)
self.ws_client.class_added.connect(self.on_class_added)

# Start client
self.ws_client.start()
```

### Available Signals

| Signal | When Emitted | Data |
|--------|--------------|------|
| `connected` | WebSocket connected | None |
| `disconnected` | WebSocket disconnected | None |
| `teacher_added` | Teacher added | dict with teacher data |
| `teacher_updated` | Teacher updated | dict with teacher data |
| `teacher_deleted` | Teacher deleted | dict with teacher_id |
| `class_added` | Class booked | dict with class data |
| `class_cancelled` | Class cancelled | dict with class data |
| `payment_added` | Payment recorded | dict with payment data |
| `settings_updated` | Settings changed | dict with settings |
| `stats_updated` | Statistics updated | dict with stats |

---

## 📊 Dashboard Section

### Stat Cards

4 کارتی ئاماری:

1. **👥 کۆی گشتی مامۆستایان**
   - Color: `#667eea` (Purple)
   - Shows total teachers count

2. **📚 کۆی گشتی وانەکان**
   - Color: `#10b981` (Green)
   - Shows total classes count

3. **💵 کۆی گشتی داهات**
   - Color: `#3b82f6` (Blue)
   - Shows total revenue in IQD

4. **⚠️ کۆی گشتی قەرز**
   - Color: `#ef4444` (Red)
   - Shows total debt in IQD

### Auto-Refresh

- هەر 30 چرکە یەکجار خۆکار نوێدەبێتەوە
- کە WebSocket ـەوە ئاگەدارکردنەوەیەک بێت یەکسەر نوێدەبێتەوە

---

## 🎯 بەشەکان (Sections)

### 1. داشبۆرد (Dashboard) 📊
- ✅ تەواو
- Stat cards
- Recent activities
- Auto-refresh

### 2. مامۆستایان (Teachers) 👥
- 🔄 بۆ داهاتوو
- Teacher list
- Add/Edit/Delete
- Search and filter

### 3. وانەکان (Classes) 📅
- 🔄 بۆ داهاتوو
- Class schedule
- Calendar view
- Booking management

### 4. پارەدان (Payments) 💰
- 🔄 بۆ داهاتوو
- Payment history
- Record new payments
- Debt management

### 5. رێکخستنەکان (Settings) ⚙️
- 🔄 بۆ داهاتوو
- System settings
- Notification settings
- Business rules

### 6. ڕاپۆرتەکان (Reports) 📈
- 🔄 بۆ داهاتوو
- Charts and graphs
- Export to PDF/Excel
- Analytics

---

## 🎨 Color Scheme

```python
PRIMARY_COLOR = "#667eea"      # Purple (light)
SECONDARY_COLOR = "#764ba2"    # Purple (dark)
SUCCESS_COLOR = "#10b981"      # Green
WARNING_COLOR = "#f59e0b"      # Orange
DANGER_COLOR = "#ef4444"       # Red
INFO_COLOR = "#3b82f6"         # Blue
```

---

## 💡 Styling Tips

### Glass-morphism Effect

```css
QFrame {
    background: rgba(255, 255, 255, 0.1);
    border-radius: 15px;
    border: 1px solid rgba(255, 255, 255, 0.2);
}
```

### Hover Effect

```css
QFrame:hover {
    background: rgba(255, 255, 255, 0.15);
}
```

### Active State

```css
QPushButton:checked {
    background: rgba(255, 255, 255, 0.2);
    border-left: 4px solid #10b981;
}
```

---

## 🔌 Connection Status Indicator

لە خوارەوەی sidebar:

- 🟢 **پەیوەندی دامەزراوە** - Connected (green)
- 🔴 **پەیوەندی پچڕا** - Disconnected (red)

```python
# Connected
self.status_label.setText("🟢 پەیوەندی دامەزراوە")
self.status_label.setStyleSheet("color: #10b981;")

# Disconnected
self.status_label.setText("🔴 پەیوەندی پچڕا")
self.status_label.setStyleSheet("color: #ef4444;")
```

---

## 🚀 Real-time Sync Features

### When something changes on website:

1. **بەڕێوەبەر** لە وێبسایت مامۆستایەک زیاددەکات
2. **WebSocket** پەیامێک دەنێرێت
3. **PyQt6** یەکسەر پەیامەکە وەردەگرێت
4. **Dashboard** خۆکار نوێدەبێتەوە
5. **ئاگەدارکردنەوە** دەردەکەوێت

---

## 📝 Example: Handling Teacher Added

```python
def on_teacher_added(self, data):
    """Handle teacher added event from WebSocket"""

    # Get teacher name
    teacher_name = data.get('name', '')

    # Show notification
    QMessageBox.information(
        self,
        "ئاگەدارکردنەوە",
        f"مامۆستای نوێ زیادکرا: {teacher_name}"
    )

    # Refresh statistics
    self.load_dashboard_stats()

    # Refresh teachers table (if on teachers tab)
    if self.content_stack.currentIndex() == 1:
        self.refresh_teachers_table()
```

---

## 🎯 Next Steps

### بۆ تەواوکردنی بەشەکانی دیکە:

1. **Teachers Section**
   - QTableWidget بۆ لیستی مامۆستایان
   - Add/Edit/Delete dialogs
   - Search and filter

2. **Classes Section**
   - QCalendarWidget بۆ ڕۆژمێر
   - Class list with QTableWidget
   - Booking dialog

3. **Payments Section**
   - Payment history table
   - Add payment dialog
   - Debt summary

4. **Settings Section**
   - Form fields for all settings
   - Save/Load functionality
   - Integration with config.py

5. **Reports Section**
   - Charts using matplotlib
   - Export to PDF
   - Data visualization

---

## 🎉 Summary

ئێستا PyQt6 ـەکە:

✅ **دیزاینێکی جوانی هەیە** وەک وێبسایتەکە
✅ **Purple gradient background**
✅ **Glass-morphism effects**
✅ **Sidebar navigation**
✅ **Real-time sync بە WebSocket**
✅ **Beautiful stat cards**
✅ **Connection status indicator**
✅ **Auto-refresh**

---

**پرۆفیشناڵترین دیزاین بۆ بەرنامەی Desktop! 🚀**

**Made with ❤️ for Kurdistan Studio**
