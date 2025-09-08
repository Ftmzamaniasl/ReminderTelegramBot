from telebot import TeleBot
import base.handler
import reminder.handler
from config import TOKEN



class Bot:
    """کلاس راه‌اندازی و اجرای ربات تلگرام."""

    def __init__(self):
        # مقداردهی توکن و ایجاد نمونه‌ای از ربات
        self.token = TOKEN
        self.bot = TeleBot(self.token)

    def start(self):   
        # اتصال هندلرهای بخش‌های مختلف ربات   
        base.handler.handle(self.bot)
        reminder.handler.handle(self.bot)
       
    def run_bot(self):
        # راه‌اندازی ترد بررسی یادآورها و آغاز polling ربات
        self.start()
        reminder.handler.start_reminder_checker(self.bot)
        self.bot.polling(none_stop=True)



if __name__ == "__main__":
    # اجرای ربات
    reminder_bot = Bot()
    reminder_bot.run_bot()























