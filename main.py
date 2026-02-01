
"""
╔══════════════════════════════════════════════════════════════════╗
║         🏢 Kurdistan Studio Manager - Main Entry Point            ║
║         DeepSeek AI Integrated Edition                            ║
║         Version: 4.2.1 (Stability Fix)                            ║
╚══════════════════════════════════════════════════════════════════╝
"""

# IMPORTANT: config must be imported FIRST to configure FFmpeg before pydub
import config

import sys
import os
import multiprocessing
import threading
import socket
import atexit
import asyncio
from PyQt6.QtWidgets import QApplication, QSystemTrayIcon, QMenu, QMessageBox
from PyQt6.QtGui import QIcon
from ui.main_window import MainWindow
from ui.modern_main_window import ModernMainWindow
from ui.themes import AppTheme
from ui.ai_trainer import AITrainerWindow
from database.schema import init_database
from bot.service import run_bot_process
from web.app import run_web_server
from services.reminder_service import run_reminder_thread
from services.advanced_reminder_service import run_advanced_reminder_thread
from services.websocket_service import WebSocketService
from services.api_manager import APIManager
from services.ai_service import AIService

# ═══════════════════════════════════════════════════════════════════
# 🚀 HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════

def is_port_in_use(port):
    """Checks if a port is already occupied."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        return s.connect_ex(('127.0.0.1', port)) == 0

def start_web_server_process():
    # Disable reloader to prevent spawning double processes
    os.environ['WERKZEUG_RUN_MAIN'] = 'true'
    try:
        run_web_server()
    except Exception as e:
        print(f"⚠️ Web Server Error: {e}")

def run_websocket_server():
    try:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        loop.run_until_complete(WebSocketService.start_server())
    except OSError as e:
        if e.errno == 10048: # Address already in use
            print(f"⚠️ WebSocket Port {config.WEBSOCKET_PORT} is busy. Skipping WebSocket server.")
        else:
            print(f"❌ WebSocket Error: {e}")
    except Exception as e:
        print(f"❌ WebSocket Unexpected Error: {e}")

def check_ollama_status():
    """Silently check if Ollama is running"""
    print("🧠 Checking Local AI (Ollama)...")
    status = APIManager.check_ollama()
    if status['can_use']:
        print(f"✅ AI Ready: {status['models']}")
        
        # Check for 32b model specifically
        has_big_model = any('32b' in m for m in status['models'])
        if not has_big_model:
            print("⚠️ NOTE: For best intelligence, please run: ollama pull deepseek-r1:32b")
        
        # 🔥 Trigger Warmup in background
        threading.Thread(target=AIService.warmup, daemon=True).start()
    else:
        print("⚠️ Warning: Ollama is not running. AI features will be disabled.")
        print("   Please run 'ollama serve' and 'ollama pull deepseek-r1:32b'")

# ═══════════════════════════════════════════════════════════════════
# 🎯 MAIN FUNCTION
# ═══════════════════════════════════════════════════════════════════

def main():
    # 🛡️ 1. Prevent Double Execution
    # If WebSocket port 5001 is in use, it means the app is likely already running (or a zombie process)
    if is_port_in_use(config.WEBSOCKET_PORT):
        print(f"\n⛔ FATAL ERROR: Port {config.WEBSOCKET_PORT} is busy.")
        print("   The application is likely already running.")
        print("   Please close the existing 'Kurdistan Studio Manager' or 'Python' processes in Task Manager.\n")
        
        # Show GUI Alert
        app = QApplication(sys.argv)
        QMessageBox.critical(None, "Already Running", 
                             "بەرنامەکە لە ئێستادا کراوەتەوە!\nتکایە دڵنیابەرەوە لە داخستنی هەموو پەنجەرەکان یان Python لە تاسک مانێجەر پێش کردنەوەی دانەیەکی نوێ.\n(Error: Port 5001 is busy)")
        sys.exit(1)

    init_database()
    bot_queue = multiprocessing.Queue()
    bot_token = config.BOT_TOKEN
    USE_MODERN_DESIGN = True
    
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False) # Keep app running for tray icon

    # Direct Startup - No Popups
    check_ollama_status()
    
    # 🛡️ 2. Process Management
    processes = []

    # Start Bot
    if bot_token and "AAFOHOGR" in bot_token:
        bot_process = multiprocessing.Process(target=run_bot_process, args=(bot_token, bot_queue))
        bot_process.start()
        processes.append(bot_process)
        print(f"✅ Telegram Bot Started")
    
    # Start Web Server
    web_process = multiprocessing.Process(target=start_web_server_process)
    web_process.start()
    processes.append(web_process)
    print("✅ Web Server Started")

    # Start Threads
    threading.Thread(target=run_reminder_thread, daemon=True).start()
    threading.Thread(target=run_advanced_reminder_thread, daemon=True).start()
    threading.Thread(target=run_websocket_server, daemon=True).start()
    print("✅ All Services Started")

    # 🛡️ 3. Cleanup Handler
    def cleanup():
        print("\n🛑 Shutting down services...")
        for p in processes:
            if p.is_alive():
                p.terminate()
                p.join()
        print("✅ Cleanup complete.")
    
    atexit.register(cleanup)

    public_url = "https://kurdistanstudio.co"

    # Apply Modern Catppuccin Theme
    AppTheme.apply_modern_style(app, dark_mode=True)

    # Main Window
    if USE_MODERN_DESIGN:
        window = ModernMainWindow(bot_queue, public_url=public_url)
    else:
        window = MainWindow(bot_queue, public_url=public_url)
    window.show()

    # 🤖 AI Trainer Window Instance
    trainer_window = AITrainerWindow()

    # 🛠️ System Tray Setup
    tray_icon = QSystemTrayIcon(QIcon(str(config.LOGO_PATH)), app)
    tray_menu = QMenu()
    
    action_open = tray_menu.addAction("Open Studio Manager")
    action_open.triggered.connect(window.show)
    
    action_ai = tray_menu.addAction("🧠 AI Trainer (زیرەک کردنی بۆت)")
    action_ai.triggered.connect(trainer_window.show)
    
    action_quit = tray_menu.addAction("Exit")
    
    def force_quit():
        cleanup()
        app.quit()
        sys.exit(0)

    action_quit.triggered.connect(force_quit)
    
    tray_icon.setContextMenu(tray_menu)
    tray_icon.show()

    try:
        exit_code = app.exec()
    except Exception as e:
        print(f"Run Error: {e}")
        exit_code = 1
    
    cleanup()
    sys.exit(exit_code)

if __name__ == "__main__":
    multiprocessing.freeze_support()
    try: 
        multiprocessing.set_start_method('spawn')
    except: 
        pass
    main()
