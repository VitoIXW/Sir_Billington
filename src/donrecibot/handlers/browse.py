from telegram import Update
from telegram.ext import ContextTypes
from pathlib import Path
from PIL import Image
import pytesseract

from ..config import DATA_DIR
from ..keyboards import build_browse_folders_kb, build_browse_files_kb
from ..utils import token_to_path, human_path
from .common import user_allowed, safe_edit_message

async def browse_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ No estás autorizado para usar DonReciBot.")
        return
    folders = [p for p in DATA_DIR.iterdir() if p.is_dir() and p.name != "tmp"]
    if not folders:
        await update.message.reply_text("No hay carpetas (aún). Guarda algún recibo primero.")
        return
    kb = build_browse_folders_kb(page=0)
    await update.message.reply_text("📁 *Carpetas* (elige una):", reply_markup=kb, parse_mode="Markdown")

async def browse_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not user_allowed(query.from_user.id):
        await query.edit_message_text("⛔ No estás autorizado para usar DonReciBot.")
        return

    parts = query.data.split("|")

    # Paginación de carpetas
    if parts[0] == "bfolders":
        page = int(parts[1])
        await safe_edit_message(query,
                                text="📁 *Carpetas* (elige una):",
                                reply_markup=build_browse_folders_kb(page=page),
                                parse_mode="Markdown")
        return

    # Abrir carpeta y listar archivos
    if parts[0] == "bfolder" and len(parts) == 3:
        folder = parts[1]; page = int(parts[2])
        folder_path = DATA_DIR / folder
        if not folder_path.exists() or not folder_path.is_dir():
            await query.edit_message_text("Esa carpeta no existe.")
            return

        exts = {".jpg", ".jpeg", ".png"}
        paths = [p for p in folder_path.iterdir() if p.is_file() and p.suffix.lower() in exts]
        if not paths:
            await safe_edit_message(query,
                                    text=f"📂 *{folder}* (vacía)\n\n↩️ Vuelve a *Carpetas*",
                                    reply_markup=build_browse_folders_kb(page=0),
                                    parse_mode="Markdown")
            return

        paths.sort(key=lambda p: p.stat().st_mtime, reverse=True)
        kb = build_browse_files_kb(folder, paths, context, page=page)
        await safe_edit_message(query,
                                text=f"📂 *{folder}* — página {page+1}",
                                reply_markup=kb,
                                parse_mode="Markdown")
        context.user_data["browse_paths"] = {"folder": folder, "paths": [str(p) for p in paths]}
        return

    # Enviar un archivo concreto
    if parts[0] == "bfile" and len(parts) >= 2:
        token = parts[1]
        folder = parts[2] if len(parts) >= 3 else None
        page = int(parts[3]) if len(parts) >= 4 else 0

        p = token_to_path(context, token)
        if not p or not Path(p).exists():
            await query.answer("Archivo no encontrado.")
            return

        chat_id = query.message.chat_id
        try:
            with open(p, "rb") as f:
                await context.bot.send_document(chat_id=chat_id, document=f,
                                                filename=Path(p).name,
                                                caption=f"📄 {human_path(Path(p))}")
        except Exception as e:
            await query.answer(f"Error al enviar: {e}")
            return

        # Volver a la lista
        if folder:
            data = context.user_data.get("browse_paths")
            if data and data.get("folder") == folder:
                paths = [Path(s) for s in data.get("paths", [])]
            else:
                folder_path = DATA_DIR / folder
                exts = {".jpg", ".jpeg", ".png"}
                paths = [x for x in folder_path.iterdir() if x.is_file() and x.suffix.lower() in exts]
                paths.sort(key=lambda x: x.stat().st_mtime, reverse=True)
            kb = build_browse_files_kb(folder, paths, context, page=page)
            await safe_edit_message(query,
                                    text=f"📂 *{folder}* — página {page+1}",
                                    reply_markup=kb,
                                    parse_mode="Markdown")
        else:
            await query.answer("Enviado ✅")
        return
