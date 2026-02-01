
"""
╔══════════════════════════════════════════════════════════════════╗
║         🧠 AI Service - DeepSeek Core Inference Engine            ║
║         High-Performance Local Intelligence Module                ║
║         Version: 6.4.0 (Natural Conversation)                     ║
╚══════════════════════════════════════════════════════════════════╝
"""

import config
from services.ai_memory import AIMemorySystem
from services.api_manager import APIManager
import traceback
import requests
import re
import time
import random

class AIService:
    _active_model = None
    _custom_training_data = ""
    _admin_users = set()

    @classmethod
    def warmup(cls):
        print("🔥 AI Engine: Warming up...")
        try:
            model = cls._resolve_model()
            requests.post(f"{config.OLLAMA_HOST}/api/chat", 
                          json={"model": model, "messages": [{"role": "user", "content": "hi"}]}, timeout=5)
            print(f"✅ AI Engine: Ready ({model})")
        except:
            print("⚠️ AI Engine: Warmup skipped")

    @classmethod
    def load_training_data(cls):
        try:
            if config.TRAINING_FILE.exists():
                with open(config.TRAINING_FILE, 'r', encoding='utf-8') as f:
                    cls._custom_training_data = f.read()
                return True
        except:
            return False

    @staticmethod
    def ask_gemini(user_input, teacher_context: str = "Guest", teacher_id: int = None, history: list = [], is_voice: bool = False) -> str:
        
        AIService.load_training_data()
        
        # 🕵️‍♂️ Check for Secret Phrase (Admin Unlock)
        norm_input = user_input.lower().replace(" ", "")
        norm_input = norm_input.replace("ی", "ی").replace("ي", "ی").replace("ێ", "ی")
        
        has_nawzad = "nawzad" in norm_input or "نەوزاد" in norm_input
        has_student = "student" in norm_input or "قوتابی" in norm_input or "خوێندکار" in norm_input
        
        if (has_nawzad and has_student) or config.SECRET_PHRASE in user_input:
            if teacher_id: AIService._admin_users.add(teacher_id)
            return "سڵاو لە گروپی قوتابیانی دکتۆر نەوزاد! 🎓\nبەخێربێن، ئێستا مێشکم بە تەواوی ئازادە بۆ هەموو پرسیارێک."

        # Determine Status
        is_admin = (teacher_id in AIService._admin_users) or (teacher_context == "Admin")
        
        # 🚫 REMOVED: Static Greeting Check (_check_simple_greeting)
        # We let the AI handle "Slaw" and "Chonit" naturally now.

        # 🧠 Deep Inference
        context_block = AIService._custom_training_data if AIService._custom_training_data else "No facts."
        
        if not history and teacher_id:
             history = AIMemorySystem.get_recent_conversation(teacher_id, limit=6)

        response = AIService._execute_deep_inference(user_input, teacher_context, history, context_block, is_admin)
        
        # 🧹 Cleanup
        final_response = AIService._clean_deepseek_response(response)

        # Safety Fallback
        if not final_response:
            final_response = "ببوورە، بیرکردنەوەکەم ئەنجامی نەبوو. تکایە دووبارە پرسیار بکە."

        # 💾 Memory
        if teacher_id:
            AIMemorySystem.save_conversation(teacher_id, teacher_context, user_input, final_response)
        
        return final_response

    @staticmethod
    def _execute_deep_inference(user_input, teacher_context, history, knowledge_context, is_admin) -> str:
        model_to_use = AIService._resolve_model()
        
        # Select Prompt
        if is_admin:
            base_prompt = config.SYSTEM_PROMPT_ADMIN
            temp = 0.8
        else:
            base_prompt = config.SYSTEM_PROMPT_EMPLOYEE
            temp = 0.4 # Slightly higher for more natural greetings

        system_msg = base_prompt.replace("{context}", knowledge_context).replace("{user_name}", teacher_context)
        
        messages = [{"role": "system", "content": system_msg}]
        
        # Inject History
        if history:
            for h in history:
                if isinstance(h, dict): messages.append(h)
        
        messages.append({"role": "user", "content": user_input})

        payload = {
            "model": model_to_use,
            "messages": messages,
            "stream": False,
            "options": {
                "temperature": temp, 
                "num_ctx": 4096
            }
        }

        try:
            response = requests.post(f"{config.OLLAMA_HOST}/api/chat", json=payload, timeout=config.OLLAMA_TIMEOUT)
            if response.status_code == 200:
                return response.json().get('message', {}).get('content', '')
        except Exception as e:
            traceback.print_exc()
            return ""
        return ""

    @staticmethod
    def _resolve_model():
        if AIService._active_model: return AIService._active_model
        status = APIManager.check_ollama()
        if status['can_use'] and status['models']:
            AIService._active_model = status['models'][0]
            return status['models'][0]
        return config.OLLAMA_MODEL

    @staticmethod
    def _clean_deepseek_response(text: str) -> str:
        if not text: return ""
        
        # Remove thinking process
        cleaned = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)
        
        # Remove labels
        cleaned = cleaned.replace("Zana:", "").replace("Bot:", "").replace("AI:", "")
        
        return cleaned.strip()
