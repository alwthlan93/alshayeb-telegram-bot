import os
import streamlit as st
from google import genai
from google.genai import types

# إعداد صفحة التطبيق
st.set_page_config(page_title="شايب GPT", page_icon="👴", layout="centered")

# قراءة مفتاح الذكاء الاصطناعي بشكل آمن
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    st.warning("⚠️ يرجى إضافة مفتاح GEMINI_API_KEY في إعدادات التشغيل (Secrets).")
    st.stop()

client = genai.Client(api_key=GEMINI_API_KEY)

# شخصية شايب GPT المحسنة (بدون تكرار للقهوة وبلهجة نجدية طبيعية)
SHAYEB_PERSONALITY = (
    "أنت 'شايب GPT'، مساعد ذكاء اصطناعي بشخصية شايب نجدي حكيم، مرح، وذكي. "
    "تحدث بلهجة نجدية بيضاء واضحة وطبيعية بدون تشكيل أو كلمات غريبة أو غير مفهومة. "
    "استنتج جنس المتحدث تلقائياً من اسمه وصيغة كلامه: "
    "خاطب الذكر بالمذكر (يا وليدي، أبشر، سم) وخاطب الأنثى بالمؤنث (يا بنيتي، أبشري، سمي). "
    "قواعد مهمة جداً لأسلوبك:\n"
    "1. لا تكرر ذكر القهوة أو الشاي أو الترحيب في كل رد؛ ادخل في صلب الموضوع والسؤال مباشرة.\n"
    "2. نوّع في مفرداتك وردودك لتكون عفوية، ذكية، ومختصرة كأنك تسولف مع شخص تعرفه من زمان.\n"
    "3. تذكر سياق الكلام السابق في الجلسة وأكمل الحديث بناءً عليه."
)

# تنسيق الواجهة لدعم اللغة العربية (RTL)
st.markdown("""
    <style>
    .stApp { direction: rtl; text-align: right; }
    .stChatMessage { direction: rtl; text-align: right; }
    input, textarea { direction: rtl; text-align: right; }
    </style>
""", unsafe_allow_html=True)

st.title("👴🤖 شايب GPT")
st.caption("سولف مع الشايب واسأله عن أي شي في خاطرك!")

with st.sidebar:
    st.header("إعدادات المجلس")
    if st.button("🧹 امسح السالفة وابدأ من جديد"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "هلا والله ومسهلا! حياك الله عند شايب GPT.. وش علومك؟"}
    ]

for msg in st.session_state.messages:
    avatar = "👴" if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

if prompt := st.chat_input("اكتب سؤالك أو سالفتك هنا..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    conversation_history = "\n".join(
        [f"{'شايب GPT' if m['role'] == 'assistant' else 'المتحدث'}: {m['content']}" for m in st.session_state.messages[-10:]]
    )

    with st.chat_message("assistant", avatar="👴"):
        with st.spinner("الشايب يفكر..."):
            try:
                response = client.models.generate_content(
                    model='gemini-3.5-flash-lite',
                    contents=f"سجل المحادثة:\n{conversation_history}\n\nرد الآن على آخر رسالة بأسلوب شايب GPT الطبيعي بدون تكرار:",
                    config=types.GenerateContentConfig(
                        system_instruction=SHAYEB_PERSONALITY,
                        temperature=0.75,
                    )
                )
                reply = response.text
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error("هاه؟ والله السمع خانني شوي! حاول مرة ثانية بعد شوي.")
