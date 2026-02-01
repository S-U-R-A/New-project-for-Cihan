
"""
╔══════════════════════════════════════════════════════════════════╗
║         🔑 API Manager - Local AI Intelligence Monitor            ║
║         Version: 4.1.0                                            ║
╚══════════════════════════════════════════════════════════════════╝
"""

import requests
import json
import config

class APIManager:
    
    @classmethod
    def check_gemini_api(cls, api_key: str = None) -> dict:
        """Deprecated: Always returns False"""
        return {"status": "removed", "can_use": False}
    
    @classmethod
    def check_ollama(cls) -> dict:
        """
        Check if Ollama is running and list available models.
        """
        try:
            # Short timeout for status check to keep UI snappy
            response = requests.get(f"{config.OLLAMA_HOST}/api/tags", timeout=2)
            
            if response.status_code == 200:
                data = response.json()
                models = [m['name'] for m in data.get('models', [])]
                
                # Check for DeepSeek specifically
                has_deepseek = any('deepseek' in m.lower() for m in models)
                
                return {
                    "status": "ok",
                    "message": f"✅ AI Connected ({len(models)} Models)",
                    "can_use": True,
                    "models": models,
                    "has_deepseek": has_deepseek
                }
            else:
                return {
                    "status": "error",
                    "message": f"❌ Server Error: {response.status_code}",
                    "can_use": False,
                    "models": []
                }
                
        except requests.exceptions.ConnectionError:
            return {
                "status": "offline",
                "message": "❌ AI Offline (Run 'ollama serve')",
                "can_use": False,
                "models": []
            }
        except Exception as e:
            return {
                "status": "error",
                "message": f"❌ Error: {str(e)[:50]}",
                "can_use": False,
                "models": []
            }
    
    @classmethod
    def save_api_key(cls, provider: str, api_key: str) -> bool:
        """Not needed for local AI, kept for interface compatibility"""
        return True
