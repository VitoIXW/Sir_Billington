from telegram import Update
from telegram.ext import ContextTypes
from datetime import datetime

from ..config import DATA_DIR
from ..utils import human_path, human_size, fmt_list_table
from .common import user_allowed

async def list_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ No estás autorizado para usar DonReciBot.")
        return

    try:
        n = int(context.args[0]) if context.args else 10
    except Exception:
        n = 10

    exts = {".jpg", ".jpeg", ".png"}
    files = []
    for p in DATA_DIR.rglob("*"):
        if p.is_file() and p.suffix.lower() in exts and "/tmp/" not in str(p).replace("\\", "/"):
            files.append(p)

    total = len(files)
    if total == 0:
        await update.message.reply_text("No hay archivos aún.")
        return

    files.sort(key=lambda p: p.stat().st_mtime, reverse=True)

    rows = []
    for p in files[:n]:
        ts_dt = datetime.fromtimestamp(p.stat().st_mtime)
        ts_str = ts_dt.strftime("%Y-%m-%d %H:%M:%S")
        rel = human_path(p)
        folder = p.parent.name
        size = human_size(p.stat().st_size)
        rows.append((ts_str, folder, size, rel))

    text = fmt_list_table(rows, total=total, shown=min(n, total))
    await update.message.reply_text(text, parse_mode="Markdown")
