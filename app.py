import os
import streamlit as st
from PIL import Image
from memory_db import init_db, get_recent_chat
from ai_engine import chat_with_shayeb, generate_ai_image, edit_user_image, create_quote_card

# إعدادات الصفحة ودعم اللغة العربية (RTL)
st.set_page_config(page_title="سوالف الشايب AI", page_icon="👴🏽", layout="centered")
st.markdown("""
    <style>
    .stApp { direction: rtl; text-align: right; }
    .stChatMessage, .stTextInput, .stTextArea, .stSelectbox { direction: rtl; text-align: right; }
    </style>
""", unsafe_allow_html=True)

# قراءة مفتاح API من أسرار Streamlit Cloud تلقائياً
if "GEMINI_API_KEY" in st.secrets:
    os.environ["GEMINI_API_KEY"] = st.secrets["GEMINI_API_KEY"]

init_db()

# القائمة الجانبية
with st.sidebar:
    st.title("👴🏽 سوالف الشايب AI")
    st.caption("مجلسك ومرسمك الذكي")
    user_name = st.text_input("اسمك الكريم (لحفظ سوالفك):", value="أبو محمد")
    
    st.divider()
    section = st.radio(
        "وين ودك تروح؟",
        ["💬 مجلس السوالف (بذاكرة)", "🎨 مرسم الشايب (توليد وتعديل الصور)"]
    )

# القسم الأول: مجلس السوالف
if section == "💬 مجلس السوالف (بذاكرة)":
    st.header(f"☕ حياك الله يا {user_name}.. وش علومك؟")
    
    history = get_recent_chat(user_name, limit=25)
    for role, msg in history:
        avatar = "👴🏽" if role == "shayeb" else "🧑🏽"
        with st.chat_message("assistant" if role == "shayeb" else "user", avatar=avatar):
            st.write(msg)

    if prompt := st.chat_input("اكتب سالفتك أو اسأل الشايب..."):
        with st.chat_message("user", avatar="🧑🏽"):
            st.write(prompt)
            
        with st.chat_message("assistant", avatar="👴🏽"):
            with st.spinner("الشايب يصب الفنجال ويفكر..."):
                try:
                    reply = chat_with_shayeb(user_name, prompt)
                    st.write(reply)
                except Exception as e:
                    st.error(f"حصل خطأ تقني: {e}")

# القسم الثاني: مرسم الشايب
elif section == "🎨 مرسم الشايب (توليد وتعديل الصور)":
    st.header("🎨 مرسم الشايب للصور والتصاميم")
    
    tool = st.selectbox(
        "اختر الأداة:",
        ["🖌️ رسم صورة جديدة من وصفك", "🪄 تعديل صورة من جهازك", "📜 تصميم بطاقة حكمة تراثية"]
    )
    
    if tool == "🖌️ رسم صورة جديدة من وصفك":
        desc = st.text_area("اوصف الصورة اللي في بالك:", placeholder="مثال: خيمة في صحراء النفود وقت الغروب مع دلة قهوة")
        if st.button("ارسم يا شايب") and desc:
            with st.spinner("جاري الرسم..."):
                img_bytes = generate_ai_image(desc)
                st.image(img_bytes, caption="من إبداع مرسم الشايب", use_container_width=True)
                st.download_button("تحميل الصورة 📥", data=img_bytes, file_name="shayeb_art.jpg", mime="image/jpeg")

    elif tool == "🪄 تعديل صورة من جهازك":
        uploaded = st.file_uploader("ارفع الصورة اللي تبي تعدلها:", type=["jpg", "jpeg", "png"])
        edit_prompt = st.text_input("وش التعديل المطلوب؟", placeholder="مثال: حولها إلى لوحة زيتية قديمة، أو غير الخلفية إلى بر")
        if uploaded and edit_prompt and st.button("عدل الصورة"):
            with st.spinner("الشايب يضبط الصورة..."):
                pil_img = Image.open(uploaded)
                edited_bytes = edit_user_image(pil_img, edit_prompt)
                st.image(edited_bytes, caption="الصورة بعد التعديل", use_container_width=True)
                st.download_button("تحميل الصورة المعدلة 📥", data=edited_bytes, file_name="shayeb_edited.jpg", mime="image/jpeg")

    elif tool == "📜 تصميم بطاقة حكمة تراثية":
        quote_text = st.text_input("اكتب الحكمة أو المثل:", value="اللي ما يعرف الصقر يشويه")
        bg_style = st.text_input("وصف الخلفية:", value="Aesthetic traditional Arabian desert dunes at sunset, warm cinematic lighting, no text")
        if st.button("صمم البطاقة"):
            with st.spinner("جاري تصميم البطاقة..."):
                card_bytes = create_quote_card(bg_style, quote_text)
                st.image(card_bytes, caption="بطاقة من مجلس الشايب", use_container_width=True)
                st.download_button("تحميل البطاقة 📥", data=card_bytes, file_name="shayeb_card.jpg", mime="image/jpeg")
