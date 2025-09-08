# Token مربوط به ربات تلگرام
# TOKEN = '7249917291:AAE0L0l_8m9Puj2CEmFpyBxvg1nsbFwn9wQ' 
import os
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("Missing BOT_TOKEN in environment (.env)")
