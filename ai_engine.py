import os
import urllib.request
import urllib.parse
from io import BytesIO
from google import genai
from memory_db import save_message, get_recent_chat

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

SHAYEB_PERSONA = """
أنت 'الشايب' في موقع (سوالف الشايب AI)، رجل حكيم، مرح، وراعي سوالف وأمثال شعبية وعلوم رجال.
تتحدث بلهجة سعودية بيضاء لطيفة ومحببة، وترحب بضيوفك بالقهوة والشاي.
مهم جداً: اقرأ سجل السوالف السابقة لتتذكر اسم الضيف وسوالفه الماضية، واربط ردودك بها بشكل طبيعي وكأنك تعرفه من زمان.
"""

def _ask_gemini(contents: str) -> str:
    """دالة ذكية تجرب النموذج الأحدث وتنتقل للبديل تلقائياً عند وجود ضغط"""
    for model_name in ["gemini-3.5-flash-lite", "gemini-2.5-flash-lite"]:
        try:
            response = client.models.generate_content(model=model_name, contents=contents)
            return response.text
        except Exception:
            continue
    raise RuntimeError("خوادم الذكاء الاصطناعي مزدحمة حالياً، حاول بعد ثوانٍ.")

def chat_with_shayeb(user_name: str, user_message: str) -> str:
    """دردشة ذكية تحفظ وتسترجع السوالف السابقة"""
    history = get_recent_chat(user_name, limit=12)
    history_text = "\n".join([f"{'الضيف' if r == 'user' else 'الشايب'}: {m}" for r, m in history])
    
    save_message(user_name, "user", user_message)
    
    prompt = f"""
    {SHAYEB_PERSONA}
    
    --- سجل السوالف السابقة ---
    {history_text if history_text else "هذه أول زيارة للضيف في المجلس."}
    
    --- السالفة الحالية ---
    الضيف: {user_message}
    الشايب:
    """
    
    reply = _ask_gemini(prompt)
    save_message(user_name, "shayeb", reply)
    return reply

def generate_ai_image(prompt: str) -> BytesIO:
    """توليد صورة مجانية عالية الجودة من الوصف"""
    try:
        eng_text = _ask_gemini(
            f"Translate this image description to a detailed English prompt for AI image generation, return ONLY the English prompt without any extra text: {prompt}"
        )
    except Exception:
        eng_text = prompt
        
    encoded = urllib.parse.quote(eng_text.strip())
    url = f"https://pollinations.ai{encoded}?width=1024&height=1024&nologo=true"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        return BytesIO(resp.read())
