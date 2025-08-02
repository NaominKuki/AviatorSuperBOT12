import telebot
from telebot import types
import os
from PIL import Image, ImageDraw, ImageFont
import random

TOKEN = os.getenv("TELEGRAM_TOKEN")
bot = telebot.TeleBot(TOKEN)

user_data = {}

@bot.message_handler(commands=['start'])
def start(message):
    chat_id = message.chat.id
    user_data[chat_id] = {}
    bot.send_message(chat_id, "👋 Welcome! Please enter your App Name:")

@bot.message_handler(func=lambda m: chat_id_not_complete(m.chat.id))
def collect_info(message):
    chat_id = message.chat.id
    if "app_name" not in user_data[chat_id]:
        user_data[chat_id]["app_name"] = message.text
        bot.send_message(chat_id, "✅ App Name saved. Now send your Game ID:")
    elif "game_id" not in user_data[chat_id]:
        user_data[chat_id]["game_id"] = message.text
        bot.send_message(chat_id, "✅ Game ID saved. Send me the Last Flew Away point:")
    elif "last_point" not in user_data[chat_id]:
        user_data[chat_id]["last_point"] = message.text
        send_prediction(chat_id)

def chat_id_not_complete(chat_id):
    return chat_id in user_data and "last_point" not in user_data[chat_id]

def generate_prediction_image(value):
    img = Image.new('RGB', (400, 200), color=(30, 30, 30))
    d = ImageDraw.Draw(img)
    try:
        font = ImageFont.truetype("arial.ttf", 40)
    except:
        font = ImageFont.load_default()
    text = f"Next Crash:
{value}x"
    d.text((50, 70), text, font=font, fill=(255, 255, 0))
    path = f"prediction_{value}.png"
    img.save(path)
    return path

def send_prediction(chat_id):
    last_point = float(user_data[chat_id]["last_point"])
    next_crash = round(last_point * (1 + random.uniform(-0.1, 0.1)), 2)
    image_path = generate_prediction_image(next_crash)
    
    markup = types.InlineKeyboardMarkup()
    btn = types.InlineKeyboardButton("➡️ Next", callback_data="next")
    markup.add(btn)
    
    with open(image_path, 'rb') as photo:
        bot.send_photo(chat_id, photo, caption="🎯 Prediction Generated!", reply_markup=markup)
    os.remove(image_path)

@bot.callback_query_handler(func=lambda call: call.data == "next")
def next_prediction(call):
    send_prediction(call.message.chat.id)

print("🤖 AviatorSuperBot12 is running...")
bot.polling()
