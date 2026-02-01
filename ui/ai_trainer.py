"""
AI Trainer Window - Modern Catppuccin Design
Train and test your AI assistant
"""

from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QTextEdit, QPushButton,
    QLabel, QMessageBox, QTabWidget, QFrame, QScrollArea,
    QSplitter, QGraphicsDropShadowEffect, QSizePolicy
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QFont, QIcon, QColor
from ui.themes import CatppuccinMocha, AppTheme
import config
import threading
import asyncio


class AIWorker(QThread):
    """Worker thread for AI queries"""
    response_ready = pyqtSignal(str)
    error_occurred = pyqtSignal(str)

    def __init__(self, message: str):
        super().__init__()
        self.message = message

    def run(self):
        try:
            from services.async_ai_service import AsyncAIService

            # Run async code in new event loop
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)

            async def get_response():
                response = ""
                async for chunk in AsyncAIService.ask_streaming(
                    self.message,
                    user_name="Admin",
                    user_id=0
                ):
                    response += chunk.content
                return response

            result = loop.run_until_complete(get_response())
            loop.close()

            self.response_ready.emit(result)

        except Exception as e:
            self.error_occurred.emit(str(e))


class GlassCard(QFrame):
    """Glass card component"""

    def __init__(self, parent=None):
        super().__init__(parent)
        c = CatppuccinMocha
        self.setStyleSheet(f"""
            QFrame {{
                background: rgba(49, 50, 68, 0.4);
                border: 1px solid rgba(205, 214, 244, 0.1);
                border-radius: 16px;
            }}
        """)

        shadow = QGraphicsDropShadowEffect(self)
        shadow.setBlurRadius(20)
        shadow.setColor(QColor(0, 0, 0, 40))
        shadow.setOffset(0, 4)
        self.setGraphicsEffect(shadow)


class AITrainerWindow(QWidget):
    """Modern AI Trainer with Catppuccin theme"""

    def __init__(self):
        super().__init__()
        self.c = CatppuccinMocha

        self.setWindowTitle("AI Trainer - Kurdistan Studio")
        self.setGeometry(200, 150, 1100, 750)
        self.setMinimumSize(900, 600)

        self._apply_styles()
        self._init_ui()
        self._check_ai_status()

    def _apply_styles(self):
        """Apply Catppuccin Mocha theme"""
        c = self.c
        self.setStyleSheet(f"""
            QWidget {{
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 {c.crust}, stop:0.5 {c.base}, stop:1 {c.mantle});
                color: {c.text};
                font-family: 'Segoe UI', 'Cairo', sans-serif;
            }}

            QTabWidget::pane {{
                background: {c.surface0};
                border: 1px solid {c.surface1};
                border-radius: 12px;
                margin-top: -1px;
            }}

            QTabBar::tab {{
                background: {c.mantle};
                color: {c.subtext0};
                padding: 14px 28px;
                margin-right: 4px;
                border-top-left-radius: 10px;
                border-top-right-radius: 10px;
                font-weight: 500;
                font-size: 14px;
            }}

            QTabBar::tab:selected {{
                background: {c.mauve};
                color: {c.crust};
                font-weight: bold;
            }}

            QTabBar::tab:hover:!selected {{
                background: {c.surface0};
                color: {c.text};
            }}

            QTextEdit {{
                background: rgba(49, 50, 68, 0.6);
                border: 2px solid rgba(205, 214, 244, 0.1);
                border-radius: 12px;
                padding: 16px;
                font-size: 14px;
                color: {c.text};
                selection-background-color: {c.mauve};
            }}

            QTextEdit:focus {{
                border: 2px solid {c.mauve};
            }}

            QPushButton {{
                background: {c.mauve};
                color: {c.crust};
                border: none;
                border-radius: 10px;
                padding: 12px 24px;
                font-weight: bold;
                font-size: 14px;
            }}

            QPushButton:hover {{
                background: {c.lavender};
            }}

            QPushButton:pressed {{
                background: {c.blue};
            }}

            QLabel {{
                color: {c.text};
            }}

            QScrollBar:vertical {{
                background: {c.mantle};
                width: 10px;
                border-radius: 5px;
            }}

            QScrollBar::handle:vertical {{
                background: {c.surface1};
                border-radius: 5px;
                min-height: 30px;
            }}

            QScrollBar::handle:vertical:hover {{
                background: {c.surface2};
            }}

            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
                height: 0;
            }}
        """)

    def _init_ui(self):
        """Initialize the UI"""
        c = self.c

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(24, 24, 24, 24)
        main_layout.setSpacing(20)

        # Header
        header_layout = QHBoxLayout()

        title = QLabel("AI Trainer")
        title.setStyleSheet(f"""
            font-size: 28px;
            font-weight: bold;
            color: {c.text};
        """)
        header_layout.addWidget(title)

        header_layout.addStretch()

        # Status indicator
        self.status_indicator = QLabel("Checking...")
        self.status_indicator.setStyleSheet(f"""
            color: {c.peach};
            font-weight: bold;
            padding: 8px 16px;
            background: rgba(250, 179, 135, 0.1);
            border-radius: 8px;
        """)
        header_layout.addWidget(self.status_indicator)

        main_layout.addLayout(header_layout)

        # Tabs
        self.tabs = QTabWidget()

        # Tab 1: Editor
        self.tab_editor = QWidget()
        self._init_editor_tab()
        self.tabs.addTab(self.tab_editor, "Knowledge Editor")

        # Tab 2: Smart Learning
        self.tab_learning = QWidget()
        self._init_learning_tab()
        self.tabs.addTab(self.tab_learning, "Smart Learning")

        # Tab 3: Test Chat
        self.tab_simulation = QWidget()
        self._init_simulation_tab()
        self.tabs.addTab(self.tab_simulation, "Test Chat")

        main_layout.addWidget(self.tabs)

    def _init_editor_tab(self):
        """Initialize the knowledge editor tab"""
        c = self.c

        layout = QVBoxLayout(self.tab_editor)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Toolbar
        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)

        btn_save = QPushButton("Save Changes")
        btn_save.clicked.connect(self._save_data)
        toolbar.addWidget(btn_save)

        btn_format = QPushButton("Auto Format")
        btn_format.setStyleSheet(f"""
            QPushButton {{
                background: {c.green};
                color: {c.crust};
            }}
            QPushButton:hover {{
                background: {c.teal};
            }}
        """)
        btn_format.clicked.connect(self._auto_format)
        toolbar.addWidget(btn_format)

        toolbar.addStretch()

        layout.addLayout(toolbar)

        # Editor
        self.editor = QTextEdit()
        self.editor.setPlaceholderText(
            "Enter knowledge facts here...\n\n"
            "Format examples:\n"
            "[Fact] The studio is located in Sulaymaniyah.\n"
            "[Fact] Hourly rate is 25,000 IQD.\n\n"
            "Q: What is the price?\n"
            "A: The price is 25,000 IQD per hour."
        )
        self._load_data()
        layout.addWidget(self.editor)

        # Help text
        help_text = QLabel(
            "Use [Fact] prefix for facts. Use Q: and A: for question-answer pairs."
        )
        help_text.setStyleSheet(f"color: {c.subtext0}; font-size: 12px;")
        layout.addWidget(help_text)

    def _init_learning_tab(self):
        """Initialize the smart learning tab"""
        c = self.c

        layout = QVBoxLayout(self.tab_learning)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # Instructions
        instructions = QLabel(
            "Add new knowledge by providing question-answer pairs.\n"
            "This is the most effective way to train the AI."
        )
        instructions.setStyleSheet(f"color: {c.subtext0};")
        layout.addWidget(instructions)

        # Question input
        q_label = QLabel("Question:")
        q_label.setStyleSheet(f"font-weight: bold; color: {c.mauve};")
        layout.addWidget(q_label)

        self.inp_question = QTextEdit()
        self.inp_question.setPlaceholderText("e.g., What are the studio hours?")
        self.inp_question.setMaximumHeight(80)
        layout.addWidget(self.inp_question)

        # Answer input
        a_label = QLabel("Answer:")
        a_label.setStyleSheet(f"font-weight: bold; color: {c.green};")
        layout.addWidget(a_label)

        self.inp_answer = QTextEdit()
        self.inp_answer.setPlaceholderText("e.g., The studio is open from 8 AM to 8 PM.")
        self.inp_answer.setMaximumHeight(100)
        layout.addWidget(self.inp_answer)

        # Add button
        btn_add = QPushButton("Add to Knowledge Base")
        btn_add.clicked.connect(self._add_qa_pair)
        layout.addWidget(btn_add)

        layout.addStretch()

    def _init_simulation_tab(self):
        """Initialize the test chat tab"""
        c = self.c

        layout = QVBoxLayout(self.tab_simulation)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(16)

        # Chat display
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.chat_display.setStyleSheet(f"""
            QTextEdit {{
                background: rgba(17, 17, 27, 0.8);
                border: 1px solid {c.surface1};
                border-radius: 12px;
                padding: 16px;
            }}
        """)
        layout.addWidget(self.chat_display)

        # Input area
        input_layout = QHBoxLayout()
        input_layout.setSpacing(12)

        self.chat_input = QTextEdit()
        self.chat_input.setMaximumHeight(60)
        self.chat_input.setPlaceholderText("Type a test message...")
        input_layout.addWidget(self.chat_input)

        btn_send = QPushButton("Send")
        btn_send.setFixedWidth(100)
        btn_send.clicked.connect(self._send_message)
        input_layout.addWidget(btn_send)

        layout.addLayout(input_layout)

    def _load_data(self):
        """Load training data from file"""
        if config.TRAINING_FILE.exists():
            try:
                with open(config.TRAINING_FILE, 'r', encoding='utf-8') as f:
                    self.editor.setText(f.read())
            except Exception as e:
                print(f"[AITrainer] Load error: {e}")

    def _save_data(self):
        """Save training data to file"""
        data = self.editor.toPlainText()
        try:
            with open(config.TRAINING_FILE, "w", encoding="utf-8") as f:
                f.write(data)
            QMessageBox.information(self, "Success", "Knowledge base saved successfully!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to save: {e}")

    def _add_qa_pair(self):
        """Add a question-answer pair"""
        q = self.inp_question.toPlainText().strip()
        a = self.inp_answer.toPlainText().strip()

        if not q or not a:
            QMessageBox.warning(self, "Missing Input", "Please fill in both question and answer.")
            return

        new_entry = f"\nQ: {q}\nA: {a}\n"
        self.editor.append(new_entry)
        self._save_data()

        self.inp_question.clear()
        self.inp_answer.clear()

        QMessageBox.information(self, "Success", "Knowledge added successfully!")

    def _auto_format(self):
        """Auto-format the knowledge base"""
        raw_text = self.editor.toPlainText()
        if not raw_text:
            return

        cleaned = ""
        lines = raw_text.split('\n')

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Keep existing formatted lines
            if line.startswith("Q:") or line.startswith("A:") or line.startswith("[Fact]"):
                cleaned += line + "\n"
            else:
                # Convert plain text to facts
                cleaned += f"[Fact] {line}\n"

        self.editor.setText(cleaned)
        self._save_data()

        QMessageBox.information(self, "Formatted", "Knowledge base has been formatted!")

    def _send_message(self):
        """Send a test message to the AI"""
        msg = self.chat_input.toPlainText().strip()
        if not msg:
            return

        c = self.c

        # Add user message to display
        self.chat_display.append(
            f'<div style="color: {c.blue}; margin: 8px 0;">'
            f'<b>You:</b> {msg}</div>'
        )

        self.chat_input.clear()

        # Start AI worker
        self.worker = AIWorker(msg)
        self.worker.response_ready.connect(self._on_response)
        self.worker.error_occurred.connect(self._on_error)
        self.worker.start()

        # Show loading
        self.chat_display.append(
            f'<div style="color: {c.overlay0}; margin: 8px 0;">'
            f'<i>AI is thinking...</i></div>'
        )

    def _on_response(self, response: str):
        """Handle AI response"""
        c = self.c

        # Remove "thinking" message (simple approach - just add new content)
        self.chat_display.append(
            f'<div style="color: {c.green}; margin: 8px 0;">'
            f'<b>Zana:</b> {response}</div>'
            f'<hr style="border-color: {c.surface1};">'
        )

    def _on_error(self, error: str):
        """Handle AI error"""
        c = self.c
        self.chat_display.append(
            f'<div style="color: {c.red}; margin: 8px 0;">'
            f'<b>Error:</b> {error}</div>'
        )

    def _check_ai_status(self):
        """Check AI connection status"""
        c = self.c

        try:
            from services.api_manager import APIManager
            status = APIManager.check_ollama()

            if status['can_use']:
                model = status['models'][0] if status['models'] else 'Unknown'
                self.status_indicator.setText(f"Connected: {model}")
                self.status_indicator.setStyleSheet(f"""
                    color: {c.green};
                    font-weight: bold;
                    padding: 8px 16px;
                    background: rgba(166, 227, 161, 0.1);
                    border-radius: 8px;
                """)
            else:
                self.status_indicator.setText("Offline")
                self.status_indicator.setStyleSheet(f"""
                    color: {c.red};
                    font-weight: bold;
                    padding: 8px 16px;
                    background: rgba(243, 139, 168, 0.1);
                    border-radius: 8px;
                """)

        except Exception as e:
            self.status_indicator.setText("Error")
            self.status_indicator.setStyleSheet(f"""
                color: {c.red};
                font-weight: bold;
                padding: 8px 16px;
                background: rgba(243, 139, 168, 0.1);
                border-radius: 8px;
            """)
