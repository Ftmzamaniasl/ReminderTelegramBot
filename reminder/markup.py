from telebot.types import *
from reminder.config import cancel_button_message

def confirm_cancel_keyboard():
    """ساخت کیبورد تایید یا کنسل برای ذخیره نهایی یادآور"""
    markup = InlineKeyboardMarkup()
    confirm_button = InlineKeyboardButton("تایید", callback_data="confirm_reminder")
    cancel_button = InlineKeyboardButton("کنسل", callback_data="cancel_reminder" )
    markup.add(confirm_button, cancel_button)
    return markup 


def cancel_keyboard():
    markup = ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    markup.add(KeyboardButton(cancel_button_message))
    return markup
