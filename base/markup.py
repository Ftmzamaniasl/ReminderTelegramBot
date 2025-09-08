from telebot.types import *


def tone_style_keyboard():
    markup = InlineKeyboardMarkup()
    button_1 = InlineKeyboardButton("دوستانه", callback_data="tone:friendly")
    button_2 = InlineKeyboardButton(" بامزه", callback_data="tone:fun")
    button_3 = InlineKeyboardButton("بی تربیت ", callback_data="tone:impolite")
    button_4 = InlineKeyboardButton("رسمی", callback_data="tone:formal")
    markup.add(button_1, button_2)
    markup.add(button_3, button_4)
    return markup 

