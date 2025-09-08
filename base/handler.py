from base.config import *
from base.markup import tone_style_keyboard
from models.model import UserTone




def handle(bot):
    """تابع ثبت هندلرهای مربوط به پیام‌های عمومی ربات"""

    @bot.message_handler(commands=['start'])
    def send_welcome(message):
        bot.reply_to(message, welcome_message, reply_markup=tone_style_keyboard())

    @bot.callback_query_handler(func=lambda call: call.data.startswith("tone:"))
    def handle_tone_callback(call):
        bot.answer_callback_query(call.id, "ذخیره شد ✅")

        user_id = call.from_user.id
        tone_key = call.data.split(":", 1)[1]      
        stored_text = TONE_STORE_MAP.get(tone_key, tone_key)
        UserTone.set(user_id=user_id, tone=stored_text)


        bot.send_message(
            call.message.chat.id, selecte_tone)


    @bot.message_handler(commands=['help'])
    def send_help(message):
        bot.reply_to(message, help_message)
