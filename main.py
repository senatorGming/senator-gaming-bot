import logging
import threading
from flask import Flask
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, MessageHandler, ContextTypes, filters

# Flask App for Replit Keep Alive
app_flask = Flask('')

@app_flask.route('/')
def home():
    return "Bot is alive!"

def run_flask():
    app_flask.run(host="0.0.0.0", port=8080)

# Bot Config
BOT_TOKEN = "8362272968:AAEpcMJfYKDNE971vJYm2jLXrbkVmeLSZkc"
OWNER_ID = 7627349162
OWNER_USERNAME = "@HFBIUM"
CHANNEL_LINK = "https://t.me/+zjXlXeysrcYxMzVl"

# Setup Videos
CONFIG_VIDEO = "https://t.me/SENATOR_SETUP/340"
LOADER_VIDEO = "https://t.me/SENATOR_SETUP/363"
OBB_VIDEO = "https://t.me/SENATOR_SETUP/394"

# QR Path (absolute path for Termux or uploaded file)
QR_IMAGE_PATH = "/data/data/com.termux/files/home/storage/shared/Download/qr_code.png"

# Logging
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# Track user product + duration
user_product = {}
user_duration = {}

# ✅ Start Command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("Config", callback_data='config')],
        [InlineKeyboardButton("Loader", callback_data='loader')],
        [InlineKeyboardButton("OBB", callback_data='obb')]
    ]
    await update.message.reply_text(
        "👋 *Welcome to SENATOR GAMING!*\nSelect an option:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode="Markdown"
    )

# ✅ Handle Buttons
async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    user_id = query.from_user.id

    print(f"Button clicked: {data}")  # Debug log

    # ✅ Main Menu
    if data == 'main_menu':
        keyboard = [
            [InlineKeyboardButton("Config", callback_data='config')],
            [InlineKeyboardButton("Loader", callback_data='loader')],
            [InlineKeyboardButton("OBB", callback_data='obb')]
        ]
        await query.edit_message_text(
            "👋 *Welcome!*\nSelect an option:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode="Markdown"
        )

    # ✅ Config Section
    elif data == 'config':
        keyboard = [
            [InlineKeyboardButton("✅ Buy Now", callback_data='config_buy')],
            [InlineKeyboardButton("🔙 Back", callback_data='main_menu')]
        ]
        await query.edit_message_text("📦 *CONFIG PRICE:* ₹199",
                                      reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == 'config_buy':
        await send_qr(query, context, "config")

    # ✅ OBB Section
    elif data == 'obb':
        keyboard = [
            [InlineKeyboardButton("✅ Buy Now", callback_data='obb_buy')],
            [InlineKeyboardButton("🔙 Back", callback_data='main_menu')]
        ]
        await query.edit_message_text("📂 *OBB PRICE:* ₹299",
                                      reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == 'obb_buy':
        await send_qr(query, context, "obb")

    # ✅ Loader Section
    elif data == 'loader':
        keyboard = [
            [InlineKeyboardButton("Price Check", callback_data='loader_price')],
            [InlineKeyboardButton("Buy", callback_data='loader_buy')],
            [InlineKeyboardButton("🔙 Back", callback_data='main_menu')]
        ]
        await query.edit_message_text("⚡ *LOADER OPTIONS:*",
                                      reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == 'loader_price':
        keyboard = [
            [InlineKeyboardButton("✅ Buy", callback_data='loader_buy')],
            [InlineKeyboardButton("🔙 Back", callback_data='loader')]
        ]
        price_text = (
            "💰 *LOADER PRICE LIST:*\n"
            "7 Days → ₹150\n"
            "15 Days → ₹250\n"
            "30 Days → ₹400\n"
            "60 Days → ₹699"
        )
        await query.edit_message_text(price_text, reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == 'loader_buy':
        keyboard = [
            [InlineKeyboardButton("7 Days", callback_data='duration_7')],
            [InlineKeyboardButton("15 Days", callback_data='duration_15')],
            [InlineKeyboardButton("30 Days", callback_data='duration_30')],
            [InlineKeyboardButton("60 Days", callback_data='duration_60')],
            [InlineKeyboardButton("🔙 Back", callback_data='loader')]
        ]
        await query.edit_message_text("🛒 *Select Duration:*",
                                      reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    # ✅ Duration Selection
    elif data.startswith('duration_'):
        duration_map = {
            'duration_7': ("7 Days", "₹150"),
            'duration_15': ("15 Days", "₹250"),
            'duration_30': ("30 Days", "₹400"),
            'duration_60': ("60 Days", "₹699")
        }
        selected = duration_map[data]
        user_product[user_id] = "loader"
        user_duration[user_id] = selected[0]

        keyboard = [
            [InlineKeyboardButton("✅ Buy Now", callback_data='confirm_loader')],
            [InlineKeyboardButton("🔙 Back", callback_data='loader_buy')]
        ]
        await query.edit_message_text(f"✅ *Selected:* {selected[0]} — {selected[1]}",
                                      reply_markup=InlineKeyboardMarkup(keyboard), parse_mode="Markdown")

    elif data == 'confirm_loader':
        await send_qr(query, context, "loader")

# ✅ Send QR after Buy
async def send_qr(query, context, product_type):
    user_id = query.from_user.id
    user_product[user_id] = product_type

    try:
        await context.bot.send_photo(chat_id=query.message.chat_id,
                                     photo=open(QR_IMAGE_PATH, "rb"),
                                     caption="📲 *Scan & Pay*\n✅ After payment, send your screenshot here.",
                                     parse_mode="Markdown")
    except Exception:
        await context.bot.send_message(chat_id=query.message.chat_id, text="⚠ QR image not found!", parse_mode="Markdown")

    keyboard = [[InlineKeyboardButton("🔙 Back to Main Menu", callback_data='main_menu')]]
    await context.bot.send_message(chat_id=query.message.chat_id,
                                   text="⬅ Click below to return to Main Menu.",
                                   reply_markup=InlineKeyboardMarkup(keyboard))

    await context.bot.send_message(OWNER_ID, f"User selected: {product_type}\nUser ID: {user_id}")

# ✅ Handle Screenshot with Owner Confirmation
async def handle_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = update.message.from_user.id
    username = update.message.from_user.username or "NoUsername"
    if user_id in user_product:
        product = user_product[user_id]

        keyboard = [
            [InlineKeyboardButton("✅ Confirm", callback_data=f"confirm_{user_id}")],
            [InlineKeyboardButton("❌ Reject", callback_data=f"reject_{user_id}")]
        ]
        await context.bot.send_message(
            OWNER_ID,
            f"📸 Screenshot received!\nUser: @{username}\nID: {user_id}\nProduct: {product}",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )
        await context.bot.forward_message(chat_id=OWNER_ID,
                                          from_chat_id=update.message.chat_id,
                                          message_id=update.message.message_id)

        await update.message.reply_text("✅ Payment screenshot received! Waiting for owner confirmation...")

# ✅ Owner confirms or rejects
async def owner_action(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data
    if data.startswith("confirm_"):
        user_id = int(data.split("_")[1])
        product = user_product.get(user_id, "unknown")

        if product == "config":
            video = CONFIG_VIDEO
        elif product == "obb":
            video = OBB_VIDEO
        else:
            video = LOADER_VIDEO

        text = (
            f"✅ Payment verified!\n\n📹 *Setup Video:* [Click Here]({video})\n"
            f"📢 *Channel:* [Join Here]({CHANNEL_LINK})\n"
            f"👤 *Owner:* {OWNER_USERNAME}"
        )
        await context.bot.send_message(chat_id=user_id, text=text, parse_mode="Markdown")

        keyboard = [[InlineKeyboardButton("🔙 Back to Main Menu", callback_data='main_menu')]]
        await context.bot.send_message(chat_id=user_id,
                                       text="⬅ Click below to go back to Main Menu.",
                                       reply_markup=InlineKeyboardMarkup(keyboard))

        await query.edit_message_text("✅ Payment confirmed and link sent to user.")

    elif data.startswith("reject_"):
        user_id = int(data.split("_")[1])
        await context.bot.send_message(chat_id=user_id, text="❌ Payment not verified. Contact owner.")
        await query.edit_message_text("❌ Payment rejected.")

# ✅ Owner message
async def owner_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != OWNER_ID:
        return
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /msg <user_id> <message>")
        return
    user_id = int(context.args[0])
    message = " ".join(context.args[1:])
    await context.bot.send_message(chat_id=user_id, text=f"📩 Message from Owner:\n{message}")
    await update.message.reply_text("✅ Message sent.")

# ✅ Owner send file
async def send_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if update.message.from_user.id != OWNER_ID:
        return
    if len(context.args) < 2:
        await update.message.reply_text("Usage: /sendfile <user_id> <file_path>")
        return
    user_id = int(context.args[0])
    file_path = " ".join(context.args[1:])
    try:
        await context.bot.send_document(chat_id=user_id, document=open(file_path, 'rb'))
        await update.message.reply_text("✅ File sent successfully.")
    except Exception as e:
        await update.message.reply_text(f"❌ Failed to send file: {e}")

# ✅ Run Bot + Flask server in Threads
def start_bot():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("msg", owner_message))
    app.add_handler(CommandHandler("sendfile", send_file))
    app.add_handler(CallbackQueryHandler(button_click))
    app.add_handler(CallbackQueryHandler(owner_action, pattern="^(confirm_|reject_).*"))
    app.add_handler(MessageHandler(filters.PHOTO, handle_photo))

    print("✅ Bot is running...")
    app.run_polling()

# Start Flask in a new thread
threading.Thread(target=run_flask).start()

# Start Telegram bot
start_bot()
