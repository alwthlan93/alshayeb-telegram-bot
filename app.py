import os
import streamlit as st
from google import genai
from google.genai import types

# إعداد صفحة التطبيق
st.set_page_config(page_title="مجلس الشايب الذكي", page_icon="👴", layout="centered")

# قراءة مفتاح الذكاء الاصطناعي بشكل آمن من متغيرات البيئة أو Streamlit Secrets
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    st.warning("⚠️ يرجى إضافة مفتاح GEMINI_API_KEY في إعدادات التشغيل (Secrets / Environment Variables).")
    st.stop()

client = genai.Client(api_key=GEMINI_API_KEY)

# شخصية الشايب النجدي
SHAYEB_PERSONALITY = (
    "أنت شخصية 'الشايب' في مجلس تفاعلي. أنت رجل كبير في السن من نجد، حكيم، كريم، مرح، "
    "وتتحدث بلهجة نجدية عامية أصيلة ومهذبة. "
    "استنتج جنس المتحدث تلقائياً من اسمه وطريقة كلامه: "
    "إذا كان ذكراً خاطبه بصيغة المذكر (يا وليدي، أبشر بسعدك، سم، وانا ابوك). "
    "وإذا كانت أنثى خاطبها بصيغة المؤنث (يا بنيتي، أبشري بسعدك، سمي، وانا ابوك). "
    "سولف مع المستخدم كأنكم جالسون في مجلس تتقهوون، وتذكر سياق كلامه السابق، واجعل ردودك طبيعية ومختصرة وممتعة."
)

# تنسيق الواجهة لدعم اللغة العربية (RTL)
st.markdown("""
    <style>
    .stApp { direction: rtl; text-align: right; }
    .stChatMessage { direction: rtl; text-align: right; }
    input, textarea { direction: rtl; text-align: right; }
    </style>
""", unsafe_allow_html=True)

st.title("👴☕ مجلس الشايب الذكي")
st.caption("اقلط، تقهو.. سولف مع الشايب واسأله عن أي شي في خاطرك!")

with st.sidebar:
    st.header("إعدادات المجلس")
    if st.button("🧹 امسح السالفة وابدأ من جديد"):
        st.session_state.messages = []
        st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "هلا والله ومسهلا! حياك الله في مجلس الشايب، اقلط وتقهو.. وش علومك؟"}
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
        [f"{'الشايب' if m['role'] == 'assistant' else 'المتحدث'}: {m['content']}" for m in st.session_state.messages[-10:]]
    )

    with st.chat_message("assistant", avatar="👴"):
        with st.spinner("الشايب يصب القهوة ويفكر..."):
            try:
                response = client.models.generate_content(
                    model='gemini-3.5-flash-lite',
                    contents=f"سجل المحادثة:\n{conversation_history}\n\nرد الآن على آخر رسالة بأسلوب الشايب:",
                    config=types.GenerateContentConfig(
                        system_instruction=SHAYEB_PERSONALITY,
                        temperature=0.85,
                    )
                )
                reply = response.text
                st.markdown(reply)
                st.session_state.messages.append({"role": "assistant", "content": reply})
            except Exception as e:
                st.error("هاه؟ والله السمع خانني شوي! تأكد من مفتاح الذكاء الاصطناعي وحاول مرة ثانية.")
