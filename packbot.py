import os
import sqlite3
import threading

from http.server import HTTPServer, BaseHTTPRequestHandler

from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup

from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes,
    MessageHandler,
    filters
)

# =========================================================
# DATABASE
# =========================================================

DB_NAME = "bot_memory.db"


def init_db():

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            gender TEXT,
            mode TEXT
        )
    """)

    conn.commit()
    conn.close()


def save_user(user_id, gender=None, mode=None):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        INSERT OR IGNORE INTO users (user_id, gender, mode)
        VALUES (?, NULL, 'friendly')
    """, (user_id,))

    if gender is not None:
        cursor.execute(
            "UPDATE users SET gender=? WHERE user_id=?",
            (gender, user_id)
        )

    if mode is not None:
        cursor.execute(
            "UPDATE users SET mode=? WHERE user_id=?",
            (mode, user_id)
        )

    conn.commit()
    conn.close()


def get_user_settings(user_id):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT gender, mode FROM users WHERE user_id=?",
        (user_id,)
    )

    result = cursor.fetchone()

    conn.close()

    if result:
        return {
            "gender": result[0],
            "mode": result[1]
        }

    return {
        "gender": None,
        "mode": "friendly"
    }


def erase_user_data(user_id):

    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM users WHERE user_id=?",
        (user_id,)
    )

    conn.commit()
    conn.close()


# =========================================================
# OWNER PROFILE
# =========================================================

async def ownersprofile(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "👑 OWNER PROFILE\n\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "👤 Name: goddex\n"
        "📧 Email: yougoddexx@gmail.com\n"
        "📱 Phone: +91 xxxxxxxxxx\n"
        "🎂 Age: 19\n"
        "🎓 College: almora diploma college\n"
        "📍 State: uttrakhand\n"
        "🇮🇳 Country: India\n"
        "💻 Role: Developer and coder\n"
        "━━━━━━━━━━━━━━━━━━\n\n"
        "🤖 About Owner:\n"
        "This bot is created and maintained by the owner.\n\n"
        "🚀AND OWNER OF PHANTHOMX.AND PHANTHOMX IS A CHANNEL TO MAINTAINED OUR SKILL,GUIDE"
    )


# =========================================================
# HELP COMMAND
# =========================================================

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await update.message.reply_text(
        "🆘 BOT HELP & FEATURES\n\n"

        "📌 CURRENT FEATURES\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "▶️ /start - Bot start karne ke liye\n"
        "👑 /ownersprofile - Bot owner ki information\n"
        "🗑️ /erase - Apna bot data erase karne ke liye\n"
        "❓ /help - Bot ke features dekhne ke liye\n"
        "📚 /resources - Resources lene ke liye\n"

        "⚙️ SETTINGS FEATURES\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "👤 Gender Preference\n"
        "🧑‍🤝‍🧑 Friendly Mode\n"
        "👨‍🏫 Teacher Mode\n\n"

        "🔑 SPECIAL KEYWORD\n"
        "━━━━━━━━━━━━━━━━━━\n"
        "💬 Keyword: goddymonor\n\n"

        "💗 Bot ko time ke saath aur useful banaya jayega."
    )


# =========================================================
# ERASE COMMAND
# =========================================================

async def erase(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "✅ Confirm",
                callback_data="erase_confirm"
            ),

            InlineKeyboardButton(
                "❌ Not Confirm",
                callback_data="erase_cancel"
            )
        ]
    ]

    await update.message.reply_text(
        "⚠️ Are you sure?\n\n"
        "Aapka bot data erase kar diya jayega.\n\n"
        "Isme settings delete hongi.\n\n"
        "Neeche option select karo 👇",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# =========================================================
# ERASE BUTTON HANDLER
# =========================================================

async def erase_button(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id

    if query.data == "erase_confirm":

        erase_user_data(user_id)

        await query.edit_message_text(
            "✅ Your bot data has been erased successfully."
        )

    elif query.data == "erase_cancel":

        await query.edit_message_text(
            "❌ Data erase cancelled."
        )


# =========================================================
# SPECIAL KEYWORD
# =========================================================

async def special_keyword(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text

    if "goddymonor" in text.lower():

        await update.message.reply_text(
            "💗 love you every one \n\n"
            "future mai aapko kuch chaiiye is bot mai to is bot ke owner ko msg kar lena \n"
            "this side goddex morom😊"
        )

        return


# =========================================================
# SETTINGS COMMAND
# =========================================================

async def settings_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    user_id = update.effective_user.id

    settings = get_user_settings(user_id)

    gender = settings["gender"] or "Not selected"
    mode = settings["mode"] or "friendly"

    keyboard = [
        [
            InlineKeyboardButton(
                "👤 Gender",
                callback_data="settings_gender"
            ),

            InlineKeyboardButton(
                "💬 Mode",
                callback_data="settings_mode"
            )
        ]
    ]

    await update.message.reply_text(
        "⚙️ BOT SETTINGS\n\n"
        f"👤 Gender: {gender}\n"
        f"💬 Mode: {mode}\n\n"
        "Neeche se setting change karo 👇",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# =========================================================
# SETTINGS BUTTON HANDLER
# =========================================================

async def settings_button(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    if query.data == "settings_gender":

        keyboard = [
            [
                InlineKeyboardButton(
                    "♂️ Male",
                    callback_data="gender_male"
                ),

                InlineKeyboardButton(
                    "♀️ Female",
                    callback_data="gender_female"
                )
            ]
        ]

        await query.edit_message_text(
            "👤 Select your gender preference 👇",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif query.data == "settings_mode":

        keyboard = [
            [
                InlineKeyboardButton(
                    "🧑‍🤝‍🧑 Friendly",
                    callback_data="mode_friendly"
                ),

                InlineKeyboardButton(
                    "👨‍🏫 Teacher",
                    callback_data="mode_teacher"
                )
            ]
        ]

        await query.edit_message_text(
            "💬 Select conversation mode 👇",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )


# =========================================================
# GENDER BUTTON
# =========================================================

async def gender_button(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id

    if query.data == "gender_male":

        save_user(user_id, gender="male")

        await query.edit_message_text(
            "♂️ Male preference selected.\n\n"
            "AI settings update ho gayi hain."
        )

    elif query.data == "gender_female":

        save_user(user_id, gender="female")

        await query.edit_message_text(
            "♀️ Female preference selected.\n\n"
            "AI settings update ho gayi hain."
        )


# =========================================================
# MODE BUTTON
# =========================================================

async def mode_button(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    user_id = query.from_user.id

    if query.data == "mode_friendly":

        save_user(user_id, mode="friendly")

        await query.edit_message_text(
            "🧑‍🤝‍🧑 Friendly Mode ON!\n\n"
            "Ab Friendly Mode selected hai 😄"
        )

    elif query.data == "mode_teacher":

        save_user(user_id, mode="teacher")

        await query.edit_message_text(
            "👨‍🏫 Teacher Mode ON!\n\n"
            "Ab Teacher Mode selected hai."
        )


# =========================================================
# RESOURCES COMMAND
# =========================================================

async def resources(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "❤ Love me",
                url="https://www.codewithharry.com/notes"
            )
        ]
    ]

    await update.message.reply_text(
        "🎥 Goddy pe bharosa karo, ek click karo\n\n"
        "Neeche link select karo 👇",

        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# =========================================================
# SERVER
# =========================================================

class H(BaseHTTPRequestHandler):

    def do_GET(self):

        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"OK")


def run_server():

    HTTPServer(
        (
            "0.0.0.0",
            int(os.environ.get("PORT", 10000))
        ),
        H
    ).serve_forever()


threading.Thread(
    target=run_server,
    daemon=True
).start()


# =========================================================
# START COMMAND
# =========================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    name = update.effective_user.first_name

    text = f"""<b>⚡️ SYSTEM ONLINE ⚡️</b>

<pre>
┌──[ GODDEX_ERA@terminal ]
│
├─ 🔓 Access Granted
├─ 👤 User  : {name}
├─ 👑 Owner : Goddex
├─ 📡 Channel : Goddex Era
└─ 🟢 Status : Connected
</pre>

<b>💀 Welcome to the matrix, {name}.</b>

<code>$ initializing bot...  [██████████] 100%</code>

🚀 Tap below to continue

🔥 <i>Powered by Goddex Era</i> 🔥"""

    keyboard = [
        [
            InlineKeyboardButton(
                "📡 Join Channel",
                url="https://t.me/goddyschannel"
            )
        ],

        [
            InlineKeyboardButton(
                "👑 Contact Owner",
                url="https://t.me/Imgodex"
            )
        ],
    ]

    await update.message.reply_text(
        text,
        parse_mode="HTML",
        reply_markup=InlineKeyboardMarkup(keyboard),
    )


# =========================================================
# BOT SETUP
# =========================================================

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN:
    raise ValueError("BOT_TOKEN environment variable is missing!")

init_db()

app = Application.builder().token(BOT_TOKEN).build()


# =========================================================
# COMMANDS
# =========================================================

app.add_handler(CommandHandler("start", start))

app.add_handler(CommandHandler("ownersprofile", ownersprofile))

app.add_handler(CommandHandler("help", help_command))

app.add_handler(CommandHandler("erase", erase))

app.add_handler(CommandHandler("resources", resources))

app.add_handler(CommandHandler("settings", settings_command))


# =========================================================
# CALLBACK BUTTONS
# =========================================================

app.add_handler(
    CallbackQueryHandler(
        erase_button,
        pattern=r"^erase_"
    )
)

app.add_handler(
    CallbackQueryHandler(
        settings_button,
        pattern=r"^settings_"
    )
)

app.add_handler(
    CallbackQueryHandler(
        gender_button,
        pattern=r"^gender_"
    )
)

app.add_handler(
    CallbackQueryHandler(
        mode_button,
        pattern=r"^mode_"
    )
)


# =========================================================
# NORMAL TEXT → SPECIAL KEYWORD
# =========================================================

app.add_handler(
    MessageHandler(
        filters.TEXT & ~filters.COMMAND,
        special_keyword
    )
)


# =========================================================
# START BOT
# =========================================================

print("Bot chal gaya!")

app.run_polling()
