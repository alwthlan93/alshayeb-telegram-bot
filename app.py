import os
import streamlit as st
import streamlit.components.v1 as components
from google import genai
from google.genai import types

AVATAR_PATH = "avatar.png" if os.path.exists("avatar.png") else "👴"
AVATAR_RAW_URL = "https://githubusercontent.com"

st.set_page_config(page_title="شايب GPT", page_icon=AVATAR_PATH, layout="centered", initial_sidebar_state="collapsed")

components.html(
    f"""
    <script>
    const head = window.parent.document.head;
    const addMeta = (name, content) => {{
        let tag = head.querySelector(`meta[name="${{name}}"]`);
        if (!tag) {{
            tag = window.parent.document.createElement('meta');
            tag.name = name;
            head.appendChild(tag);
        }}
        tag.content = content;
    }};
    const addLink = (rel, href) => {{
        let link = head.querySelector(`link[rel="${{rel}}"]`);
        if (!link) {{
            link = window.parent.document.createElement('link');
            link.rel = rel;
            head.appendChild(link);
        }}
        link.href = href;
    }};
    addMeta('apple-mobile-web-app-capable', 'yes');
    addMeta('apple-mobile-web-app-status-bar-style', 'black-translucent');
    addMeta('apple-mobile-web-app-title', 'شايب GPT');
    addLink('apple-touch-icon', '{AVATAR_RAW_URL}');
    addLink('icon', '{AVATAR_RAW_URL}');
    </script>
    """,
    height=0,
)

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY") or st.secrets.get("GEMINI_API_KEY", "")

if not GEMINI_API_KEY:
    st.warning("⚠️ يرجى إضافة مفتاح GEMINI_API_KEY في إعدادات التشغيل (Secrets).")
    st.stop()

client = genai.Client(api_key=GEMINI_API_KEY)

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

st.markdown("""
    <style>
    @import url('https://googleapis.com');

    html, body, [class*="css"], .stApp {
        font-family: 'Tajawal', sans-serif !important;
        background: linear-gradient(135deg, #0f172a 0%, #1e1b4b 50%, #0f172a 100%) !important;
    }

    [data-testid="stSidebar"], [data-testid="collapsedControl"] {
        display: none !important;
    }

    .header-box {
        text-align: center;
        padding: 10px 10px 15px 10px;
        direction: rtl;
    }
    .header-title {
        font-size: 36px !important;
        font-weight: 700 !important;
        color: #fbbf24 !important;
        margin-bottom: 5px !important;
    }
    .header-subtitle {
        font-size: 18px !important;
        color: #cbd5e1 !important;
        margin-bottom: 12px !important;
    }
    .status-badge {
        display: inline-block;
        background: rgba(16, 185, 129, 0.15);
        color: #34d399;
        border: 1px solid rgba(52, 211, 153, 0.3);
        padding: 4px 14px;
        border-radius: 20px;
        font-size: 14px;
        font-weight: 500;
    }

    .stButton > button {
        background: rgba(255, 255, 255, 0.08) !important;
        color: #e2e8f0 !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        border-radius: 20px !important;
        font-size: 15px !important;
        padding: 4px 18px !important;
        margin: 0 auto !important;
        display: block !important;
    }

    .stChatMessage {
        direction: rtl !important;
        text-align: right !important;
        padding: 16px 20px !important;
        border-radius: 22px !important;
        margin-bottom: 16px !important;
        backdrop-filter: blur(12px) !important;
        box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2) !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-user"]) {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.28), rgba(139, 92, 246, 0.22)) !important;
        border: 1px solid rgba(167, 139, 250, 0.35) !important;
        border-right: 4px solid #a78bfa !important;
    }

    [data-testid="stChatMessage"]:has([data-testid="chatAvatarIcon-assistant"]) {
        background: rgba(30, 41, 59, 0.65) !important;
        border: 1px solid rgba(251, 191, 36, 0.25) !important;
        border-right: 4px solid #fbbf24 !important;
    }

    .stChatMessage p, .stChatMessage li {
        font-size: 20px !important;
        line-height: 1.75 !important;
        color: #f8fafc !important;
    }

    [data-testid="stChatMessageAvatar"] img, [data-testid="stChatMessageAvatar"] div {
        width: 44px !important;
        height: 44px !important;
        border-radius: 50% !important;
        border: 2px solid rgba(255, 255, 255, 0.15) !important;
    }

    [data-testid="stChatInput"] {
        background: rgba(15, 23, 42, 0.85) !important;
        border-radius: 25px !important;
        border: 1px solid rgba(167, 139, 250, 0.3) !important;
    }
    .stChatInputContainer textarea {
        direction: rtl !important;
        text-align: right !important;
        font-size: 18px !important;
        font-family: 'Tajawal', sans-serif !important;
        color: #ffffff !important;
    }
    </style>
""", unsafe_allow_html=True)

st.markdown("""
    <div class="header-box">
        <div class="header-title">👴 شايب GPT</div>
        <div class="header-subtitle">سولف مع الشايب واسأله عن أي شي في خاطرك!</div>
        <div class="status-badge">● متصل ومستعد للسوالف</div>
    </div>
""", unsafe_allow_html=True)

if st.button("🧹 سالفة جديدة"):
    st.session_state.messages = []
    st.rerun()

if "messages" not in st.session_state:
    st.session_state.messages = [
        {"role": "assistant", "content": "هلا والله ومسهلا! حياك الله عند شايب GPT.. وش علومك؟"}
    ]

for msg in st.session_state.messages:
    avatar = AVATAR_PATH if msg["role"] == "assistant" else "👤"
    with st.chat_message(msg["role"], avatar=avatar):
        st.markdown(msg["content"])

if prompt := st.chat_input("اكتب سؤالك أو سالفتك هنا..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user", avatar="👤"):
        st.markdown(prompt)

    conversation_history = "\n".join(
        [f"{'شايب GPT' if m['role'] == 'assistant' else 'المتحدث'}: {m['content']}" for m in st.session_state.messages[-10:]]
    )

    with st.chat_message("assistant", avatar=AVATAR_PATH):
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
