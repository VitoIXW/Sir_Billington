from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from pathlib import Path
from typing import List

from .utils import list_folders, file_to_token

# ---------- Guardar ----------
def build_folder_keyboard(tmpname: str, page: int = 0, page_size: int = 8) -> InlineKeyboardMarkup:
    folders = list_folders()
    start = page * page_size
    items = folders[start:start + page_size]

    rows = []
    for i in range(0, len(items), 2):
        row = [InlineKeyboardButton(items[i], callback_data=f"save|{items[i]}|{tmpname}")]
        if i + 1 < len(items):
            row.append(InlineKeyboardButton(items[i+1], callback_data=f"save|{items[i+1]}|{tmpname}"))
        rows.append(row)

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"folders|{page-1}|{tmpname}"))
    nav.append(InlineKeyboardButton("➕ Nueva carpeta", callback_data=f"new|{tmpname}"))
    if start + page_size < len(folders):
        nav.append(InlineKeyboardButton("➡️", callback_data=f"folders|{page+1}|{tmpname}"))
    if nav:
        rows.append(nav)

    rows.append([InlineKeyboardButton("↩️ Volver", callback_data=f"back|{tmpname}")])
    return InlineKeyboardMarkup(rows)

def build_initial_keyboard(tmpname: str, suggested: str) -> InlineKeyboardMarkup:
    keyboard = [
        [InlineKeyboardButton(f"Guardar en: {suggested}", callback_data=f"save|{suggested}|{tmpname}")],
        [
            InlineKeyboardButton("unknown", callback_data=f"save|unknown|{tmpname}"),
            InlineKeyboardButton("Seleccionar carpeta…", callback_data=f"folders|0|{tmpname}")
        ],
        [InlineKeyboardButton("Crear carpeta nueva", callback_data=f"new|{tmpname}")]
    ]
    return InlineKeyboardMarkup(keyboard)

# ---------- Navegar ----------
def _shorten(name: str, maxlen: int = 30) -> str:
    return name if len(name) <= maxlen else name[:maxlen-1] + "…"

def build_browse_folders_kb(page: int = 0, page_size: int = 8) -> InlineKeyboardMarkup:
    folders = list_folders()
    start = page * page_size
    items = folders[start:start + page_size]

    rows = []
    for i in range(0, len(items), 2):
        row = [InlineKeyboardButton(f"📁 {items[i]}", callback_data=f"bfolder|{items[i]}|0")]
        if i + 1 < len(items):
            row.append(InlineKeyboardButton(f"📁 {items[i+1]}", callback_data=f"bfolder|{items[i+1]}|0"))
        rows.append(row)

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"bfolders|{page-1}"))
    if start + page_size < len(folders):
        nav.append(InlineKeyboardButton("➡️", callback_data=f"bfolders|{page+1}"))
    if nav:
        rows.append(nav)

    return InlineKeyboardMarkup(rows)

def build_browse_files_kb(folder: str, paths: List[Path], context, page: int = 0, page_size: int = 8) -> InlineKeyboardMarkup:
    start = page * page_size
    items = paths[start:start + page_size]

    rows = []
    for p in items:
        token = file_to_token(context, p)
        label = f"📄 {_shorten(p.name)}"
        rows.append([InlineKeyboardButton(label, callback_data=f"bfile|{token}|{folder}|{page}")])

    nav = [InlineKeyboardButton("↩️ Carpetas", callback_data=f"bfolders|0")]
    if page > 0:
        nav.append(InlineKeyboardButton("⬅️", callback_data=f"bfolder|{folder}|{page-1}"))
    total = len(paths)
    if (page + 1) * page_size < total:
        nav.append(InlineKeyboardButton("➡️", callback_data=f"bfolder|{folder}|{page+1}"))
    rows.append(nav)

    return InlineKeyboardMarkup(rows)
