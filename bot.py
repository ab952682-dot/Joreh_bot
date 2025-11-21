import os
from flask import Flask, request
from telegram import Bot, Update
from telegram.ext import Dispatcher, CommandHandler, MessageHandler, Filters
import json

TOKEN = os.getenv("BOT_TOKEN")
ADMIN = int(os.getenv("ADMIN_ID"))

EPISODES_FILE = "episodes.json"
VIP_FILE = "vip.json"

app = Flask(__name__)
bot = Bot(TOKEN)

def load(file):
    try:
        return json.load(open(file))
    except:
        return []

def save(file, data):
    json.dump(data, open(file, "w"))

def start(update, context):
    update.message.reply_text("به ربات پادکست جرعه خوش آمدی!\n\n"
                              "/buy برای خرید اشتراک\n"
                              "/episodes برای دریافت اپیزودها")

def buy(update, context):
    update.message.reply_text(
        "برای خرید اشتراک این لینک را باز کنید:\n"
        "https://your-payment-link.com\n\n"
        "بعد از پرداخت، رسید را ارسال کنید."
    )

def add_episode(update, context):
    if update.message.from_user.id != ADMIN:
        update.message.reply_text("اجازه نداری.")
        return

    file = update.message.document or update.message.audio or update.message.video
    if not file:
        update.message.reply_text("فایل اپیزود را بفرست.")
        return

    eps = load(EPISODES_FILE)
    eps.append(file.file_id)
    save(EPISODES_FILE, eps)

    update.message.reply_text("اپیزود ذخیره شد ✔️")

def episodes(update, context):
    user_id = update.message.from_user.id
    vip = load(VIP_FILE)

    if user_id not in vip:
        update.message.reply_text("ابتدا اشتراک بخر.")
        return

    eps = load(EPISODES_FILE)
    if not eps:
        update.message.reply_text("اپیزودی ثبت نشده.")
        return

    for e in eps:
        bot.send_document(update.effective_chat.id, e)

dispatcher = Dispatcher(bot, None, workers=0)

dispatcher.add_handler(CommandHandler("start", start))
dispatcher.add_handler(CommandHandler("buy", buy))
dispatcher.add_handler(CommandHandler("add_episode", add_episode))
dispatcher.add_handler(CommandHandler("episodes", episodes))

@app.route(f"/{TOKEN}", methods=["POST"])
def webhook():
    update = Update.de_json(request.get_json(force=True), bot)
    dispatcher.process_update(update)
    return "ok"

@app.route("/")
def index():
    return "Bot Server Running"
