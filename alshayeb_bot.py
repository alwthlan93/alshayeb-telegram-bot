import os
import random
import telebot
from telebot import types

TOKEN = os.getenv("BOT_TOKEN", "YOUR_BOT_TOKEN_HERE")
bot = telebot.TeleBot(TOKEN)

proverbs = [
    "يا وليدي: اللي ما يعرف الصقر يشويه!",
    "اسمع مني: مد رجولك على قد لحافك، ولا تناظر اللي فوقك تتعب.",
    "حكمة اليوم: الصبر مفتاح الفرج، والعجلة من الشيطان.",
    "تذكر دائماً: الجار قبل الدار، والرفيق قبل الطريق.",
    "يا ولدي: من طلع من داره قل مقداره، خلك حول أهلك وربعك."
]

stories = [
    "على أيامنا كنا نمشي للمدرسة حافين بالقايلة، وأنتم الحين المكيف يضرب فيكم وتقولون تعبانين!",
    "قهوتنا أول لها ريحة تصحي الفريج كله، ماهي بقهوتكم هذي اللي كنها موية مغسلة!",
    "يا زين أول، لا جوالات ولا شاشات، نجتمع بالمشب ونسولف لين يأذن الفجر.",
    "أقولك سالفة؟ مرة ضعنا بالبر ومعنا دلة وحدة وتمر، وطلعنا منها رجال يعتمد عليهم!"
]

advice_list = [
    "نصيحتي لك: بر بوالديك، ترى الدنيا سلف ودين.",
    "لا تأجل عمل اليوم لبكرة، الكسل ما يجيب إلا الفقر.",
    "احفظ قرشك الأبيض ليومك الأسود، ولا تصرف فلوسك على خرابيط.",
    "خلك سمح وطيب مع الناس، الكلمة الطيبة صدقة."
]

def main_menu():
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    btn1 = types.KeyboardButton("📜 عطني حكمة")
    btn2 = types.KeyboardButton("☕ سالفة من أول")
    btn3 = types.KeyboardButton("💡 انصحني يا عم")
    btn4 = types.KeyboardButton("👋 سلام عليكم")
    markup.add(btn1, btn2, btn3, btn4)
    return markup

@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_name = message.from_user.first_name
    welcome_text = (
        f"هلا والله ومسهلا يا {user_name}! حياك الله في مجلس الشايب 👴☕\n"
        "اقلط، تقهو، واختر وش تبي من الأزرار اللي تحت:"
    )
    bot.send_message(message.chat.id, welcome_text, reply_markup=main_menu())

@bot.message_handler(func=lambda message: True)
def handle_messages(message):
    text = message.text

    if text == "📜 عطني حكمة":
        bot.reply_to(message, random.choice(proverbs))
    elif text == "☕ سالفة من أول":
        bot.reply_to(message, random.choice(stories))
    elif text == "💡 انصحني يا عم":
        bot.reply_to(message, random.choice(advice_list))
    elif text == "👋 سلام عليكم" or "سلام" in text:
        bot.reply_to(message, "وعليكم السلام ورحمة الله وبركاته! هلا باللي لفانا، علومك يا وليدي؟")
    elif "قهوة" in text or "شاي" in text:
        bot.reply_to(message, "أبشر بسعدك! الحين أصب لك فنجال يعدل المزاج ☕")
    else:
        bot.reply_to(message, "هاه؟ ارفع صوتك شوي ما أسمع زين، أو اضغط على الأزرار اللي تحت يا وليدي!")

if __name__ == "__main__":
    print("بوت الشايب شغال ومتربع في المجلس...")
    bot.infinity_polling()
