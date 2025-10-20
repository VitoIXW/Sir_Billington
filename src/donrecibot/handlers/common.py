from telegram.error import BadRequest
from telegram import Update
from telegram.ext import ContextTypes

from ..config import ALLOWED_USER_ID

def user_allowed(user_id: int) -> bool:
    if not ALLOWED_USER_ID:
        return False
    try:
        return int(ALLOWED_USER_ID) == int(user_id)
    except Exception:
        return False

async def id_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.effective_user.id
    await update.message.reply_text(f"Tu Telegram ID es: `{uid}`", parse_mode="Markdown")

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ No estás autorizado para usar DonReciBot.")
        return
    await update.message.reply_text(
        "🗂️ *DonReciBot* listo.\n"
        "Envíame *fotos* de tickets/facturas y las guardaré organizadas.\n\n"
        "Comandos:\n"
        "/list [n] — ver últimos archivos (por defecto 10)\n"
        "/browse — navegar carpetas y enviar un recibo\n"
        "/carpetas — alias de /browse\n"
        "/id — ver tu Telegram ID\n",
        parse_mode="Markdown"
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ No estás autorizado para usar DonReciBot.")
        return
    await update.message.reply_text(
        "/start — Iniciar\n"
        "/list [n] — Listar últimos archivos formateados\n"
        "/browse — Navegar carpetas y pedir un recibo\n"
        "/carpetas — Alias de /browse\n"
        "/id — Mostrar tu Telegram ID",
        parse_mode="Markdown"
    )

async def safe_edit_message(query, *, text: str | None = None, reply_markup=None, parse_mode="Markdown"):
    try:
        if text is None:
            await query.edit_message_reply_markup(reply_markup=reply_markup)
        else:
            await query.edit_message_text(text, parse_mode=parse_mode, reply_markup=reply_markup)
    except BadRequest as e:
        if "Message is not modified" in str(e):
            return
        raise
