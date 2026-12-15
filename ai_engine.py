import os
import urllib.request
import urllib.parse
from io import BytesIO
from google import genai
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display
from memory_db import save_message, get_recent_chat

client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

SHAYEB_PERSONA = """
أنت 'الشايب' في موقع (سوالف الشايب AI)، رجل حكيم، مرح، وراعي سوالف وأمثال شعبية وعلوم رجال.
تتحدث بلهجة سعودية بيضاء لطيفة ومحببة، وترحب بضيوفك بالقهوة والشاي.
مهم جداً: اقرأ سجل السوالف السابقة لتتذكر اسم الضيف وسوالفه الماضية، واربط ردودك بها بشكل طبيعي وكأنك تعرفه من زمان.
"""

def _ask_gemini(contents):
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
    """توليد صورة مجانية عالية الجودة فوراً"""
    try:
        eng_text = _ask_gemini(
            f"Translate this image description to a detailed English prompt for AI image generation, return ONLY the English prompt without any extra text: {prompt}"
        ).strip()
    except Exception:
        eng_text = prompt  # استخدام الوصف مباشرة إذا كان خادم الترجمة مزدحماً
        
    eng_prompt = urllib.parse.quote(eng_text)
    url = f"https://pollinations.ai{eng_prompt}?width=1024&height=1024&nologo=true"
    
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return BytesIO(resp.read())

def edit_user_image(uploaded_image: Image.Image, edit_instruction: str) -> BytesIO:
    """تعديل صورة مرفوعة عبر تحليلها وإعادة رسمها بالتعديل المطلوب"""
    eng_text = _ask_gemini([
        uploaded_image,
        f"Describe this image in detail in English, then apply this modification to the description: '{edit_instruction}'. Return ONLY the final combined English image generation prompt without any extra words."
    ]).strip()
    
    eng_prompt = urllib.parse.quote(eng_text)
    url = f"https://pollinations.ai{eng_prompt}?width=1024&height=1024&nologo=true"
    
    req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
    with urllib.request.urlopen(req, timeout=45) as resp:
        return BytesIO(resp.read())

def create_quote_card(bg_prompt: str, arabic_quote: str) -> BytesIO:
    """توليد خلفية تراثية وكتابة حكمة الشايب عليها"""
    img_stream = generate_ai_image(bg_prompt)
    img = Image.open(img_stream).convert("RGB")
    draw = ImageDraw.Draw(img)
    
    reshaped = arabic_reshaper.reshape(arabic_quote)
    bidi_text = get_display(reshaped)
    
    font = ImageFont.load_default(size=36)
    width, height = img.size
    draw.rectangle([(0, height - 140), (width, height)], fill=(20, 20, 20))
    draw.text((width / 2, height - 70), bidi_text, fill="white", font=font, anchor="mm")
    
    output = BytesIO()
    img.save(output, format="JPEG")
    output.seek(0)
    return output
