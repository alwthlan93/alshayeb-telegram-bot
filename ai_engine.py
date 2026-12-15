import os
from io import BytesIO
from google import genai
from google.genai import types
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

def chat_with_shayeb(user_name: str, user_message: str) -> str:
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
    
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )
    reply = response.text
    save_message(user_name, "shayeb", reply)
    return reply

def generate_ai_image(prompt: str) -> BytesIO:
    """توليد صورة جديدة من وصف نصي باستخدام نموذج Gemini المجاني"""
    response = client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=f"قم بتوليد صورة عالية الجودة وواقعية بناءً على الوصف التالي: {prompt}"
    )
    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            return BytesIO(part.inline_data.data)
    raise ValueError("لم يتم إرجاع صورة، جرّب تغيير الوصف قليلاً.")


def edit_user_image(uploaded_image: Image.Image, edit_instruction: str) -> BytesIO:
    response = client.models.generate_content(
        model="gemini-2.5-flash-image",
        contents=[uploaded_image, f"قم بتعديل هذه الصورة حسب الطلب التالي بدقة عالية: {edit_instruction}"]
    )
    for part in response.candidates[0].content.parts:
        if part.inline_data is not None:
            return BytesIO(part.inline_data.data)
    raise ValueError("لم يتمكن النموذج من إرجاع الصورة المعدلة.")

def create_quote_card(bg_prompt: str, arabic_quote: str) -> BytesIO:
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
