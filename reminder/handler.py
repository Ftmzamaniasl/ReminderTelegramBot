from datetime import datetime, timedelta
import threading
import time as time_module
import jdatetime

from config import *
from models.model import Reminder, UserTone
from reminder.config import *
from reminder.markup import *
from reminder.time_service import parse_time_text, parse_activity_text



user_reminders = {} 
user_states = {}  
user_activity_log = {}  

MAX_ACTIVITY_LENGTH = 120
MAX_TIME_TEXT_LENGTH = 100
MAX_REMINDERS_PER_USER = 150
MAX_REMINDERS_PER_30_MIN = 30


def handle(bot):
    """ثبت هندلرهای مربوط به ثبت یادآوری"""

    @bot.message_handler(commands=['remind'])
    def ask_reminder_text(message):
        chat_id = message.chat.id
        current_state = user_states.get(chat_id)

        reminder_count = len(Reminder.get_by_user(chat_id))
        if reminder_count >= MAX_REMINDERS_PER_USER:
            bot.reply_to(message, f"""⛔ شما بیش از {MAX_REMINDERS_PER_USER}
                        یادآوری ثبت کرده‌اید.لطفاً ابتدا برخی را حذف کنید.""")
            return

        now = datetime.now()
        timestamps = user_activity_log.get(chat_id, [])
        timestamps = [t for t in timestamps if now - t < timedelta(minutes=30)]
        if len(timestamps) >= MAX_REMINDERS_PER_30_MIN:
            bot.reply_to(message, f"""⛔ در هر نیم‌ساعت فقط می‌تونید 
                        {MAX_REMINDERS_PER_30_MIN} یادآوری ثبت کنید. لطفاً کمی صبر کنید.""")
            return
        
        timestamps.append(now)
        user_activity_log[chat_id] = timestamps

        if current_state == 'active':
            bot.reply_to(message, already_in_process_error)
            return

        user_states[chat_id] = 'active'
        bot.reply_to(message, get_reminder_message)
        bot.register_next_step_handler(message, get_reminder_text)


    def get_reminder_text(message):
        if message.text.strip() in ["/remind"]:
            user_states[message.chat.id] = 'idle'
            bot.reply_to(message, already_in_process_error)
            bot.register_next_step_handler(message, get_reminder_text)
            return
        
        if message.text.strip() in ["/cancel", "/start"]:
            user_states[message.chat.id] = 'idle'
            bot.reply_to(message, cancel_remind)
            return
        
        if message.text.strip() == cancel_button_message:
            user_states[message.chat.id] = 'idle'
            bot.reply_to(message, cancel_remind, reply_markup=cancel_keyboard())
            return

        if len(message.text.strip()) > MAX_ACTIVITY_LENGTH:
            bot.reply_to(message, f"""⛔ متن فعالیت خیلی طولانیه. لطفاً حداکثر 
                        {MAX_ACTIVITY_LENGTH} کاراکتر بنویسید.""",
                        reply_markup=cancel_keyboard())
            bot.register_next_step_handler(message, get_reminder_text)
            return
        tone = UserTone.get(message.chat.id)
        activity = parse_activity_text(message.text,tone.tone )
        if activity == get_message_agin:
            bot.reply_to(message, get_message_agin, reply_markup=cancel_keyboard())
            bot.register_next_step_handler(message, get_reminder_text)
            return

        user_reminders[message.chat.id] = {
            'text': activity,
            'message': message.text,
            'user_id': message.chat.id
        }
        bot.reply_to(message, get_reminder_time_message, reply_markup=cancel_keyboard())
        bot.register_next_step_handler(message, get_reminder_time)



    def get_reminder_time(message):
        if message.text.strip() in ["/remind"]:
            user_states[message.chat.id] = 'idle'
            bot.reply_to(message, already_in_process_error)
            bot.register_next_step_handler(message, get_reminder_text)
            return

        if message.text.strip() in ["/cancel", "/start"]:
            user_states[message.chat.id] = 'idle'
            bot.reply_to(message, cancel_remind)
            return
        
        if message.text.strip() == cancel_button_message:
            user_states[message.chat.id] = 'idle'
            bot.reply_to(message, cancel_remind, reply_markup=cancel_keyboard())
            return 
        
        if len(message.text.strip()) > MAX_TIME_TEXT_LENGTH:
            bot.reply_to(message, f"""⛔ متن زمان خیلی طولانیه. لطفاً حداکثر 
                        {MAX_TIME_TEXT_LENGTH} کاراکتر بنویسید.""",
                        reply_markup=cancel_keyboard())
            bot.register_next_step_handler(message, get_reminder_time)
            return

        reminder_time = parse_time_text(message.text)
        if reminder_time == get_time_agin:
            bot.reply_to(message, get_time_agin, reply_markup=cancel_keyboard())
            bot.register_next_step_handler(message, get_reminder_time)
            return
        
        user_reminders[message.chat.id]['time'] = reminder_time
        reminder_text = user_reminders[message.chat.id]['message']
        bot.reply_to(message, f"یادآوری ثبت شد:\n\nمتن: {reminder_text}\nزمان : {reminder_time}",
                     reply_markup=confirm_cancel_keyboard())



    @bot.callback_query_handler(func=lambda call: call.data == "confirm_reminder")
    def confirm_reminder(call):
        data = user_reminders.get(call.message.chat.id)
        Reminder.create(data['user_id'], data['text'], data['time'])
        bot.send_message(call.message.chat.id, confirm_message)
        bot.edit_message_reply_markup(chat_id=call.message.chat.id,
                                    message_id=call.message.message_id, reply_markup=None)

        user_states[call.message.chat.id] = 'idle'


    @bot.callback_query_handler(func=lambda call: call.data == "cancel_reminder")
    def cancel_reminder(call):
        bot.send_message(call.message.chat.id, cancel_message)
        bot.edit_message_reply_markup(chat_id=call.message.chat.id, 
                                    message_id=call.message.message_id, reply_markup=None)
        user_states[call.message.chat.id] = 'idle'


    @bot.message_handler(commands=['start'])
    def start_handler(message):
        user_states[message.chat.id] = 'idle'
        bot.reply_to(message, start_message)



def start_reminder_checker(bot):
    """شروع ترد جداگانه برای بررسی و ارسال یادآورها"""

    def check_reminders():
        while True:
            now = jdatetime.datetime.now().strftime('%Y-%m-%d %H:%M')
            try:
                reminders = Reminder.get_by_time(now)
                for reminder in reminders:
                    try:
                        bot.send_message(reminder.user_id, f"⏰ یادآوری: {reminder.text}")
                        Reminder.delete(reminder)
                    except Exception as e:
                        print(f"❗️Error sending reminder: {e}")
            except Exception as e:
                print(f"❗️Database error: {e}")

            time_module.sleep(3)

    threading.Thread(target=check_reminders, daemon=True).start()
