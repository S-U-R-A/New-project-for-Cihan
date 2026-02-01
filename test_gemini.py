import google.generativeai as genai
import config

try:
    genai.configure(api_key=config.GEMINI_API_KEY)
    model = genai.GenerativeModel('gemini-2.0-flash')
    response = model.generate_content('hello')
    print("✅ SUCCESS:", response.text)
except Exception as e:
    print("❌ ERROR:", type(e).__name__)
    print("MESSAGE:", str(e))
