"""
Async AI Service - Streaming Ollama Integration
Prevents timeout issues with streaming responses
"""

import asyncio
import aiohttp
import json
import re
import time
from typing import Optional, AsyncGenerator, Callable, List, Dict, Any
from dataclasses import dataclass
from enum import Enum
import config
from services.ai_memory import AIMemorySystem

class AIStatus(Enum):
    IDLE = "idle"
    THINKING = "thinking"
    STREAMING = "streaming"
    COMPLETE = "complete"
    ERROR = "error"


@dataclass
class StreamChunk:
    """Represents a chunk of streaming response"""
    content: str
    is_final: bool
    status: AIStatus
    elapsed_time: float = 0.0


class AsyncAIService:
    """
    Asynchronous AI Service with streaming support.
    Prevents timeout issues by using chunked responses.
    """

    _active_model: Optional[str] = None
    _admin_users: set = set()
    _custom_training_data: str = ""
    _session: Optional[aiohttp.ClientSession] = None

    @classmethod
    async def get_session(cls) -> aiohttp.ClientSession:
        """Get or create aiohttp session"""
        if cls._session is None or cls._session.closed:
            timeout = aiohttp.ClientTimeout(
                total=None,  # No total timeout for streaming
                connect=10,
                sock_read=300  # 5 minutes for slow responses
            )
            cls._session = aiohttp.ClientSession(timeout=timeout)
        return cls._session

    @classmethod
    async def close_session(cls):
        """Close the aiohttp session"""
        if cls._session and not cls._session.closed:
            await cls._session.close()
            cls._session = None

    @classmethod
    def load_training_data(cls) -> str:
        """Load custom training data from file"""
        try:
            if config.TRAINING_FILE.exists():
                with open(config.TRAINING_FILE, 'r', encoding='utf-8') as f:
                    cls._custom_training_data = f.read()
                    return cls._custom_training_data
        except Exception as e:
            print(f"[AsyncAI] Training data load error: {e}")
        return ""

    @classmethod
    async def check_ollama_status(cls) -> Dict[str, Any]:
        """Check if Ollama is running and available"""
        try:
            session = await cls.get_session()
            async with session.get(
                f"{config.OLLAMA_HOST}/api/tags",
                timeout=aiohttp.ClientTimeout(total=5)
            ) as response:
                if response.status == 200:
                    data = await response.json()
                    models = [m['name'] for m in data.get('models', [])]
                    return {
                        "available": True,
                        "models": models,
                        "has_deepseek": any('deepseek' in m.lower() for m in models)
                    }
        except Exception as e:
            print(f"[AsyncAI] Ollama check failed: {e}")

        return {"available": False, "models": [], "has_deepseek": False}

    @classmethod
    async def resolve_model(cls) -> str:
        """Resolve the best available model"""
        if cls._active_model:
            return cls._active_model

        status = await cls.check_ollama_status()
        if status['available'] and status['models']:
            # Prefer 32b model, fallback to any deepseek, then first available
            for model in status['models']:
                if '32b' in model.lower():
                    cls._active_model = model
                    return model

            for model in status['models']:
                if 'deepseek' in model.lower():
                    cls._active_model = model
                    return model

            cls._active_model = status['models'][0]
            return cls._active_model

        return config.OLLAMA_MODEL

    @classmethod
    def _build_messages(
        cls,
        user_input: str,
        user_name: str,
        is_admin: bool,
        history: List[Dict],
        context: str
    ) -> List[Dict]:
        """Build the message array for Ollama"""

        # Select prompt based on role
        if is_admin:
            base_prompt = config.SYSTEM_PROMPT_ADMIN
            temp = 0.8
        else:
            base_prompt = config.SYSTEM_PROMPT_EMPLOYEE
            temp = 0.4

        system_msg = base_prompt.replace("{context}", context).replace("{user_name}", user_name)

        messages = [{"role": "system", "content": system_msg}]

        # Add history
        for h in history:
            if isinstance(h, dict):
                messages.append(h)

        # Add current user message
        messages.append({"role": "user", "content": user_input})

        return messages

    @classmethod
    def _clean_response(cls, text: str) -> str:
        """Clean DeepSeek response (remove thinking tags, etc.)"""
        if not text:
            return ""

        # Remove thinking process
        cleaned = re.sub(r'<think>.*?</think>', '', text, flags=re.DOTALL)

        # Remove labels
        cleaned = cleaned.replace("Zana:", "").replace("Bot:", "").replace("AI:", "")

        return cleaned.strip()

    @classmethod
    async def ask_streaming(
        cls,
        user_input: str,
        user_name: str = "Guest",
        user_id: Optional[int] = None,
        history: Optional[List[Dict]] = None,
        on_chunk: Optional[Callable[[StreamChunk], None]] = None
    ) -> AsyncGenerator[StreamChunk, None]:
        """
        Stream AI response chunk by chunk.
        This prevents timeout issues with long-running inference.

        Usage:
            async for chunk in AsyncAIService.ask_streaming("Hello"):
                print(chunk.content, end="", flush=True)
        """
        start_time = time.time()

        # Check for admin unlock
        norm_input = user_input.lower().replace(" ", "")
        norm_input = norm_input.replace("ی", "ی").replace("ي", "ی").replace("ێ", "ی")

        has_nawzad = "nawzad" in norm_input or "نەوزاد" in norm_input
        has_student = "student" in norm_input or "قوتابی" in norm_input or "خوێندکار" in norm_input

        if (has_nawzad and has_student) or config.SECRET_PHRASE in user_input:
            if user_id:
                cls._admin_users.add(user_id)
            unlock_msg = "سڵاو لە گروپی قوتابیانی دکتۆر نەوزاد! 🎓\nبەخێربێن، ئێستا مێشکم بە تەواوی ئازادە بۆ هەموو پرسیارێک."
            yield StreamChunk(unlock_msg, True, AIStatus.COMPLETE, time.time() - start_time)
            return

        # Load training data
        cls.load_training_data()
        context = cls._custom_training_data or "No custom facts."

        # Get history if not provided
        if history is None and user_id:
            history = AIMemorySystem.get_recent_conversation(user_id, limit=6)
        history = history or []

        # Determine admin status
        is_admin = (user_id in cls._admin_users) or (user_name == "Admin")

        # Build messages
        messages = cls._build_messages(user_input, user_name, is_admin, history, context)

        # Resolve model
        model = await cls.resolve_model()

        # Prepare streaming request
        payload = {
            "model": model,
            "messages": messages,
            "stream": True,
            "options": {
                "temperature": 0.8 if is_admin else 0.4,
                "num_ctx": 4096
            }
        }

        full_response = ""

        try:
            session = await cls.get_session()

            # Send streaming request
            async with session.post(
                f"{config.OLLAMA_HOST}/api/chat",
                json=payload
            ) as response:

                if response.status != 200:
                    error_text = await response.text()
                    yield StreamChunk(
                        f"AI Error: {error_text[:100]}",
                        True,
                        AIStatus.ERROR,
                        time.time() - start_time
                    )
                    return

                # Process streaming response
                async for line in response.content:
                    if not line:
                        continue

                    try:
                        data = json.loads(line.decode('utf-8'))

                        if 'message' in data and 'content' in data['message']:
                            chunk_content = data['message']['content']
                            full_response += chunk_content

                            chunk = StreamChunk(
                                chunk_content,
                                data.get('done', False),
                                AIStatus.STREAMING if not data.get('done') else AIStatus.COMPLETE,
                                time.time() - start_time
                            )

                            yield chunk

                            if on_chunk:
                                on_chunk(chunk)

                        if data.get('done', False):
                            break

                    except json.JSONDecodeError:
                        continue

        except asyncio.TimeoutError:
            yield StreamChunk(
                "ببوورە، کاتەکە تەواو بوو. تکایە دووبارە هەوڵ بدەرەوە.",
                True,
                AIStatus.ERROR,
                time.time() - start_time
            )
            return

        except aiohttp.ClientError as e:
            yield StreamChunk(
                f"Connection error: {str(e)[:50]}",
                True,
                AIStatus.ERROR,
                time.time() - start_time
            )
            return

        except Exception as e:
            yield StreamChunk(
                f"Unexpected error: {str(e)[:50]}",
                True,
                AIStatus.ERROR,
                time.time() - start_time
            )
            return

        # Clean and save response
        final_response = cls._clean_response(full_response)

        if user_id and final_response:
            AIMemorySystem.save_conversation(user_id, user_name, user_input, final_response)

    @classmethod
    async def ask(
        cls,
        user_input: str,
        user_name: str = "Guest",
        user_id: Optional[int] = None,
        history: Optional[List[Dict]] = None,
        is_voice: bool = False
    ) -> str:
        """
        Non-streaming version that collects all chunks.
        For backwards compatibility with existing code.
        """
        full_response = ""

        async for chunk in cls.ask_streaming(user_input, user_name, user_id, history):
            full_response += chunk.content

        cleaned = cls._clean_response(full_response)

        if not cleaned:
            cleaned = "ببوورە، بیرکردنەوەکەم ئەنجامی نەبوو. تکایە دووبارە پرسیار بکە."

        return cleaned

    @classmethod
    async def warmup(cls):
        """Warm up the AI model"""
        print("[AsyncAI] Warming up...")
        try:
            model = await cls.resolve_model()

            session = await cls.get_session()
            payload = {
                "model": model,
                "messages": [{"role": "user", "content": "hi"}],
                "stream": False
            }

            async with session.post(
                f"{config.OLLAMA_HOST}/api/chat",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=10)
            ) as response:
                if response.status == 200:
                    print(f"[AsyncAI] Warmup complete ({model})")
                    return True

        except Exception as e:
            print(f"[AsyncAI] Warmup skipped: {e}")

        return False


# Synchronous wrapper for backwards compatibility
class AIServiceSync:
    """Synchronous wrapper for AsyncAIService"""

    @staticmethod
    def ask(user_input: str, user_name: str = "Guest", user_id: int = None, history: list = None, is_voice: bool = False) -> str:
        """Synchronous ask method"""
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            result = loop.run_until_complete(
                AsyncAIService.ask(user_input, user_name, user_id, history, is_voice)
            )
            return result
        except Exception as e:
            print(f"[AIServiceSync] Error: {e}")
            return "ببوورە، کێشەیەک ڕوویدا."
        finally:
            loop.close()
