import os
import sys
from pathlib import Path

# ═══════════════════════════════════════════════════════════════
# 🎵 FFMPEG PATH - Must be set BEFORE pydub is imported anywhere
# ═══════════════════════════════════════════════════════════════

_BASE = Path(__file__).parent.absolute()
_FFMPEG_BIN = _BASE / "bin"

# Add FFmpeg bin to PATH so pydub can find it
if _FFMPEG_BIN.exists():
    os.environ["PATH"] = str(_FFMPEG_BIN) + os.pathsep + os.environ.get("PATH", "")

import json

# ═══════════════════════════════════════════════════════════════
# 📁 BASE PATHS & DIRECTORIES
# ═══════════════════════════════════════════════════════════════

BASE_DIR = _BASE
DATA_DIR = BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
LOGO_PATH = IMAGES_DIR / "logo.png"
DB_PATH = DATA_DIR / "studio.db"
BACKUP_DIR = DATA_DIR / "backups"
LOGS_DIR = BASE_DIR / "logs"
INVOICES_DIR = BASE_DIR / "invoices"
WEB_TEMPLATE_DIR = BASE_DIR / "web" / "templates"
WEB_STATIC_DIR = BASE_DIR / "web" / "static"
CONFIG_FILE = DATA_DIR / "settings.json"
TRAINING_FILE = DATA_DIR / "ai_training_data.txt"
TEMP_DIR = BASE_DIR / "temp" # For audio files
BIN_DIR = BASE_DIR / "bin" # New folder for FFmpeg

# Ensure directories exist
for path in [DATA_DIR, ASSETS_DIR, IMAGES_DIR, BACKUP_DIR, LOGS_DIR, INVOICES_DIR, WEB_TEMPLATE_DIR, WEB_STATIC_DIR, TEMP_DIR, BIN_DIR]:
    path.mkdir(parents=True, exist_ok=True)

# ═══════════════════════════════════════════════════════════════
# 🧠 EXTENSIVE KNOWLEDGE BASE (BRAIN)
# ═══════════════════════════════════════════════════════════════

DEFAULT_KNOWLEDGE = """
[Fact] ناوم زانایە.
[Fact] کارمەندی ستۆدیۆی کوردستانم.
[Fact] نرخی تۆمارکردن ٢٥٠٠٠ دینارە بۆ هەر کاتژمێرێک.
[Fact] شوێنمان لە سلێمانییە.
[Fact] کاتی دەوام ٨ بەیانی بۆ ٨ شەو.
"""

if not TRAINING_FILE.exists() or TRAINING_FILE.stat().st_size < 100:
    with open(TRAINING_FILE, "w", encoding="utf-8") as f:
        f.write(DEFAULT_KNOWLEDGE)

# ═══════════════════════════════════════════════════════════════
# 🎯 APPLICATION INFO
# ═══════════════════════════════════════════════════════════════

APP_NAME = "Kurdistan Studio Manager"
APP_VERSION = "6.4.1 (Stable)"
ORG_NAME = "Kurdistan Studio"
ADMIN_CONTACT = "@surabo2"
SECRET_PHRASE = "ئێمە گروپی قوتابیانی دکتۆر نەوزادین"

# ═══════════════════════════════════════════════════════════════
# 🔐 CREDENTIALS
# ═══════════════════════════════════════════════════════════════

BOT_TOKEN = "8439037559:AAFOHOGR5CFUg8g2xEXMjqiF0LGDW0SpqFQ"
EMAIL_ADDRESS = "kurdistanstudio1@gmail.com"
EMAIL_PASSWORD = "yvysjghaneaszqov"
EMAIL_SMTP_SERVER = "smtp.gmail.com"
EMAIL_SMTP_PORT = 587

# ═══════════════════════════════════════════════════════════════
# 🧠 AI SETTINGS
# ═══════════════════════════════════════════════════════════════

AI_PROVIDER = "ollama" 
OLLAMA_HOST = "http://127.0.0.1:11434"
OLLAMA_MODEL = "deepseek-r1:32b" 
OLLAMA_TIMEOUT = 120

# 🎭 ROLE: EMPLOYEE (NATURAL & SMART)
# Removed rigid restrictions. Allowed small talk.
SYSTEM_PROMPT_EMPLOYEE = """
You are **Zana**, a friendly and smart employee at **Kurdistan Studio**.
**Language:** Sorani Kurdish (ckb) ONLY.

[INSTRUCTIONS]
1. **Be Natural:** Speak like a real Kurdish person, not a robot. If the user asks "How are you?", say you are fine and ask about them.
2. **Knowledge:** Use the [CONTEXT] to answer studio questions (Prices, Location).
3. **Conversational:** If the user greets you, greet them back warmly. Do NOT just list services unless asked.
4. **Style:** Use emojis (🌸, 🎙️) but don't overdo it.
5. **Format:** Output ONLY the final response in Sorani Kurdish.

[CONTEXT]
{context}

[USER]
Name: {user_name}
"""

# 👑 ROLE: ADMIN
SYSTEM_PROMPT_ADMIN = """
You are **Zana**, the Assistant for **Dr. Nawzad's Student Group**.
**Language:** Sorani Kurdish.

[INSTRUCTIONS]
1. You are intelligent and free. Answer anything.
2. Be creative and helpful.
3. Output answer outside of thinking tags.

[CONTEXT]
{context}

[USER]
Name: {user_name} (ADMIN)
"""

# ═══════════════════════════════════════════════════════════════
# 🌐 WEB CONFIG
# ═══════════════════════════════════════════════════════════════

WEB_HOST = "0.0.0.0"
WEB_PORT = 5000
SECRET_KEY = "KurdistanStudioDeepSeekKey!@#2026"
WEBSOCKET_PORT = 5001

# ═══════════════════════════════════════════════════════════════
# 📋 BUSINESS RULES
# ═══════════════════════════════════════════════════════════════

DEFAULT_HOURLY_RATE = 25000
OPENING_HOUR = 8
CLOSING_HOUR = 20
CURRENCY = "IQD"
CURRENCY_SYMBOL = "دینار"

class SettingsManager:
    @staticmethod
    def load_settings():
        if CONFIG_FILE.exists():
            try:
                with open(CONFIG_FILE, 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                    globals().update(settings)
                    return settings
            except Exception:
                pass
        return {}

    @staticmethod
    def save_settings(settings: dict):
        try:
            with open(CONFIG_FILE, 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=4, ensure_ascii=False)
            globals().update(settings)
            return True
        except Exception as e:
            print(f"❌ Error saving settings: {e}")
            return False

SettingsManager.load_settings()

# ═══════════════════════════════════════════════════════════════
# 🎵 FFMPEG CONFIGURATION (Must run before pydub is imported elsewhere)
# ═══════════════════════════════════════════════════════════════

def _configure_ffmpeg():
    """Configure FFmpeg for pydub before any other module imports it"""
    import shutil
    import subprocess

    ffmpeg_path = None
    ffprobe_path = None

    # 1. Check local bin directory first
    local_ffmpeg = BIN_DIR / "ffmpeg.exe"
    local_ffprobe = BIN_DIR / "ffprobe.exe"

    if local_ffmpeg.exists():
        # Verify it works
        try:
            result = subprocess.run(
                [str(local_ffmpeg), "-version"],
                capture_output=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            if result.returncode == 0:
                ffmpeg_path = str(local_ffmpeg)
                ffprobe_path = str(local_ffprobe) if local_ffprobe.exists() else None
        except Exception:
            pass

    # 2. Check system PATH
    if not ffmpeg_path:
        system_ffmpeg = shutil.which("ffmpeg")
        if system_ffmpeg:
            ffmpeg_path = system_ffmpeg
            system_ffprobe = shutil.which("ffprobe")
            if system_ffprobe:
                ffprobe_path = system_ffprobe

    # 3. Configure pydub if FFmpeg found
    if ffmpeg_path:
        try:
            from pydub import AudioSegment
            AudioSegment.converter = ffmpeg_path
            AudioSegment.ffmpeg = ffmpeg_path
            if ffprobe_path:
                AudioSegment.ffprobe = ffprobe_path
            print(f"[OK] FFmpeg configured: {ffmpeg_path}")
        except ImportError:
            pass  # pydub not installed
    else:
        print("[WARN] FFmpeg not found. Voice messages may not work.")

# Run FFmpeg configuration immediately
_configure_ffmpeg()
