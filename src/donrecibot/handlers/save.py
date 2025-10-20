from telegram import Update
from telegram.ext import ContextTypes
from PIL import Image
import pytesseract

from ..config import DATA_DIR
from ..keyboards import build_initial_keyboard, build_folder_keyboard
from ..utils import classify_text, human_path, now_dt, build_readable_filename, ensure_unique_path
from .common import user_allowed, safe_edit_message

# Foto recibida -> sugerir carpetas / crear nueva
async def photo_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ No estás autorizado para usar DonReciBot.")
        return

    msg = update.message
    user = msg.from_user
    photo = msg.photo[-1]
    file = await context.bot.get_file(photo.file_id)

    tmp_dt = now_dt()
    tmp_filename = DATA_DIR / "tmp" / f"{user.id}_{tmp_dt.strftime('%Y-%m-%d_%H%M%S')}.jpg"
    await file.download_to_drive(str(tmp_filename))

    ocr_text = ""
    try:
        img = Image.open(tmp_filename)
        ocr_text = pytesseract.image_to_string(img, lang='spa+eng')
    except Exception:
        pass

    suggested = classify_text(ocr_text) or "unknown"
    reply_markup = build_initial_keyboard(tmp_filename.name, suggested)
    preview = (ocr_text.strip()[:800] or "(vacío)")
    await msg.reply_text(
        f"📸 Imagen recibida.\n\n"
        f"🔎 Origen detectado: *{suggested}*\n\n"
        f"🧠 OCR (preliminar):\n{preview}\n\n"
        f"Elige carpeta de destino:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

# Texto con nombre de carpeta nueva
async def text_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not user_allowed(update.effective_user.id):
        await update.message.reply_text("⛔ No estás autorizado para usar DonReciBot.")
        return
    if "awaiting_new_folder_for" not in context.user_data:
        return

    tmpname = context.user_data.pop("awaiting_new_folder_for")
    folder_name = update.message.text.strip().replace("/", "_")
    if not folder_name:
        await update.message.reply_text("Nombre vacío. Intenta otra vez.")
        return

    tmp_path = DATA_DIR / "tmp" / tmpname
    if not tmp_path.exists():
        await update.message.reply_text("Archivo temporal no encontrado. Reenvía la foto.")
        return

    dest_folder = DATA_DIR / folder_name
    dest_folder.mkdir(exist_ok=True)

    dt = now_dt()
    base_name = build_readable_filename(dt, ext=tmp_path.suffix or ".jpg")
    dest_path = ensure_unique_path(dest_folder, base_name)
    tmp_path.replace(dest_path)

    await update.message.reply_text(
        f"✅ Guardado en `{folder_name}` como `{dest_path.name}`.\n"
        f"Ruta: `{human_path(dest_path)}`",
        parse_mode="Markdown"
    )

# Botones del flujo de guardado
async def save_button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    if not user_allowed(query.from_user.id):
        await query.edit_message_text("⛔ No estás autorizado para usar DonReciBot.")
        return

    parts = query.data.split("|")

    # Paginación de carpetas
    if parts[0] == "folders":
        page = int(parts[1]); tmpname = parts[2]
        await safe_edit_message(query, reply_markup=build_folder_keyboard(tmpname, page=page))
        return

    # Volver a la pantalla inicial (re-sugerir)
    if parts[0] == "back":
        tmpname = parts[1]
        suggested = "unknown"
        tmp_path = DATA_DIR / "tmp" / tmpname
        if tmp_path.exists():
            try:
                ocr_text = pytesseract.image_to_string(Image.open(tmp_path), lang='spa+eng')
                suggested = classify_text(ocr_text) or "unknown"
            except Exception:
                pass
        await safe_edit_message(query, reply_markup=build_initial_keyboard(tmpname, suggested))
        return

    # Guardar en carpeta elegida
    if parts[0] == "save" and len(parts) == 3:
        folder = parts[1]; tmpname = parts[2]
        tmp_path = DATA_DIR / "tmp" / tmpname
        if not tmp_path.exists():
            await query.edit_message_text("Archivo temporal no encontrado. Reenvía la foto.")
            return

        dest_folder = DATA_DIR / folder
        dest_folder.mkdir(exist_ok=True)

        dt = now_dt()
        base_name = build_readable_filename(dt, ext=tmp_path.suffix or ".jpg")
        dest_path = ensure_unique_path(dest_folder, base_name)
        tmp_path.replace(dest_path)

        await query.edit_message_text(
            f"✅ Guardado en `{dest_folder.name}` como `{dest_path.name}`.\n"
            f"Ruta: `{human_path(dest_path)}`",
            parse_mode="Markdown"
        )
        return

    # Crear carpeta nueva
    if parts[0] == "new" and len(parts) == 2:
        tmpname = parts[1]
        context.user_data["awaiting_new_folder_for"] = tmpname
        await query.edit_message_text("✍️ Escribe ahora el *nombre de la nueva carpeta*.", parse_mode="Markdown")
        return
