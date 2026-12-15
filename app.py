import os
import uuid
import base64
import streamlit as st

# قراءة المفتاح أولاً قبل استيراد محرك الذكاء الاصطناعي
if "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

from memory_db import init_db, get_recent_chat
from ai_engine import chat_with_shayeb, generate_ai_image

AVATAR_PATH = "avatar.png" if os.path.exists("avatar.png") else "👴🏽"
BG_PATH = "majlis_bg.jpg" if os.path.exists("majlis_bg.jpg") else ("avatar.png" if os.path.exists("avatar.png") else "")

st.set_page_config(
    page_title="سوالف الشايب AI",
    page_icon=AVATAR_PATH,
    layout="centered",
    initial_sidebar_state="collapsed"
)

def get_base64_image(image_path: str) -> str:
    if image_path and os.path.exists(image_path):
        with open(image_path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

bg_b64 = get_base64_image(BG_PATH)
avatar_b64 = get_base64_image("avatar.png")

if avatar_b64:
    st.markdown(f"""
        <link rel="apple-touch-icon" href="data:image/png;base64,{avatar_b64}">
        <link rel="icon" type="image/png" href="data:image/png;base64,{avatar_b64}">
    """, unsafe_allow_html=True)

st.markdown(f"""
    <style>
    @import url('https://googleapis.com');
    
    html, body, [class*="css"] {{
        font-family: 'Cairo', sans-serif !important;
        direction: rtl;
        text-align: right;
    }}
    
    #MainMenu, header, footer {{visibility: hidden;}}
    
    .stApp {{
        background-image: linear-gradient(rgba(18, 12, 8, 0.82), rgba(14, 9, 6, 0.90)), url("data:image/jpeg;base64,{bg_b64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}
    
    .shayeb-header {{
        background: rgba(34, 22, 14, 0.92);
        border: 1px solid #b58d52;
        border-radius: 20px;
        padding: 18px 22px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        margin-bottom: 16px;
        box-shadow: 0 6px 20px rgba(0,0,0,0.45);
    }}
    .shayeb-header-text h1 {{
        color: #e6c384;
        font-size: 24px;
        font-weight: 700;
        margin: 0;
    }}
    .shayeb-header-text p {{
        color: #d6c3a5;
        font-size: 13px;
        margin: 4px 0 0 0;
    }}
    .shayeb-avatar-ring {{
        width: 68px;
        height: 68px;
        border-radius: 50%;
        border: 2px solid #d4af72;
        object-fit: cover;
        background-color: #2b1d12;
    }}
    
    .stTabs [data-baseweb="tab-list"] {{
        gap: 10px;
        background-color: rgba(28, 18, 11, 0.85);
        padding: 6px;
        border-radius: 16px;
        border: 1px solid rgba(181, 141, 82, 0.35);
    }}
    .stTabs [data-baseweb="tab"] {{
        border-radius: 12px;
        color: #d6c3a5;
        font-weight: 600;
        padding: 8px 18px;
        flex: 1;
        justify-content: center;
    }}
    .stTabs [aria-selected="true"] {{
        background-color: #d4af72 !important;
        color: #1c120b !important;
        font-weight: 700 !important;
    }}
    
    [data-testid="stChatMessage"] {{
        background-color: rgba(38, 25, 16, 0.88);
        border: 1px solid rgba(181, 141, 82, 0.4);
        border-radius: 18px;
        padding: 14px 18px;
        margin-bottom: 12px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.25);
    }}
    [data-testid="stChatMessage"] p {{
        color: #f5ebd9 !important;
        font-size: 15px;
        line-height: 1.6;
    }}
    
    .stButton>button {{
        background-color: #d4af72;
        color: #1c120b;
        font-weight: 700;
        border-radius: 14px;
        border: none;
        padding: 8px 16px;
        width: 100%;
    }}
    .stButton>button:hover {{
        background-color: #e5c388;
        color: #000000;
    }}
    </style>
""", unsafe_allow_html=True)

init_db()

if "guest" not in st.query_params:
    st.query_params["guest"] = str(uuid.uuid4())[:8]
guest_id = st.query_params["guest"]

# 1. بطاقة الهيدر العلوية
avatar_html = f'<img src="data:image/png;base64,{avatar_b64}" class="shayeb-avatar-ring">' if avatar_b64 else '<div style="font-size:42px;">👴🏽</div>'
st.markdown(f"""
    <div class="shayeb-header">
        <div class="shayeb-header-text">
            <h1>سوالف الشايب AI</h1>
            <p>مجلسك الذكي.. قهوتك جاهزة وسوالفك محفوظة</p>
        </div>
        {avatar_html}
    </div>
""", unsafe_allow_html=True)

# 2. تبويبات التطبيق الرئيسية
tab_chat, tab_image = st.tabs(["💬 مجلس السوالف", "🖼️ توليد الصور"])

# التبويب الأول: مجلس السوالف
with tab_chat:
    col_empty, col_btn = st.columns([3, 1])
    with col_btn:
        if st.button("✨ سالفة جديدة"):
            st.query_params["guest"] = str(uuid.uuid4())[:8]
            st.rerun()

    history = get_recent_chat(guest_id, limit=25)
    if not history:
        with st.chat_message("assistant", avatar=AVATAR_PATH):
            st.write("يا هلا ومسهلا بالضيف! اقلط وتقهو.. وش علومك اليوم؟ ☕")
            
    for role, msg in history:
        avatar = AVATAR_PATH if role == "shayeb" else "🧑🏽"
        with st.chat_message("assistant" if role == "shayeb" else "user", avatar=avatar):
            st.write(msg)

# التبويب الثاني: توليد الصور مباشرة
with tab_image:
    desc = st.text_area("اوصف الصورة اللي في بالك:", placeholder="مثال: خيمة في صحراء النفود وقت الغروب مع دلة قهوة")
    if st.button("ارسم يا شايب 🖌️") and desc:
        try:
            with st.spinner("الشايب يرسم لك الصورة..."):
                img_bytes = generate_ai_image(desc)
                st.image(img_bytes, caption="من إبداع الشايب", use_container_width=True)
                st.download_button("تحميل الصورة 📥", data=img_bytes, file_name="shayeb_art.jpg", mime="image/jpeg")
        except Exception:
            st.warning("السموحة منك، خادم الصور مشغول شوي.. جرّب تضغط الزر مرة ثانية.")

# 3. مربع الكتابة خارج التبويبات ليبقى ثابتاً دائماً في أسفل الشاشة
if prompt := st.chat_input("اكتب سالفتك أو اسأل الشايب..."):
    try:
        with st.spinner("الشايب يصب الفنجال ويفكر..."):
            chat_with_shayeb(guest_id, prompt)
        st.rerun()
    except Exception:
        st.warning("السموحة منك يا ضيفنا، الشبكة عليها ضغط هالحين.. جرّب ترسل سالفتك مرة ثانية ☕")
