import hashlib
from datetime import datetime
from pathlib import Path
from typing import Optional, List

from .config import DATA_DIR, TZ
from .vendors import KNOWN_VENDORS

# Tiempo
def now_dt() -> datetime:
    from datetime import datetime as _dt
    return _dt.utcnow() if TZ is None else _dt.now(TZ)

def build_readable_filename(dt: datetime, ext: str = ".jpg") -> str:
    # YYYY-MM-DD_HHMMSS.ext
    return f"{dt.strftime('%Y-%m-%d_%H%M%S')}{ext.lower()}"

def ensure_unique_path(folder: Path, filename: str) -> Path:
    p = folder / filename
    if not p.exists():
        return p
    stem, ext = p.stem, p.suffix
    i = 1
    while True:
        candidate = folder / f"{stem}_{i}{ext}"
        if not candidate.exists():
            return candidate
        i += 1

# Varios
def human_path(p: Path) -> str:
    try:
        return str(p.relative_to(DATA_DIR))
    except Exception:
        return str(p)

def human_size(num_bytes: int) -> str:
    units = ["B", "KB", "MB", "GB"]
    size = float(num_bytes)
    for u in units:
        if size < 1024 or u == units[-1]:
            if u == "B":
                return f"{int(size)} {u}"
            return f"{size:.1f} {u}"
        size /= 1024.0
    return f"{size:.1f} GB"

def list_folders(exclude: set[str] | None = None) -> List[str]:
    exclude = exclude or set()
    names = []
    for q in DATA_DIR.iterdir():
        if q.is_dir() and q.name not in {"tmp"} and q.name not in exclude:
            names.append(q.name)
    names.sort()
    return names

def classify_text(ocr_text: Optional[str]) -> Optional[str]:
    text = (ocr_text or "").lower()
    for key, kws in KNOWN_VENDORS.items():
        for kw in kws:
            if kw in text:
                return key
    return None

# Tokens (para callback_data seguros)
def _ensure_token_store(context) -> dict:
    store = context.user_data.get("file_tokens")
    if store is None:
        store = {}
        context.user_data["file_tokens"] = store
    return store

def file_to_token(context, path: Path) -> str:
    store = _ensure_token_store(context)
    s = str(path)
    token = hashlib.md5(s.encode("utf-8")).hexdigest()[:12]
    store[token] = s
    return token

def token_to_path(context, token: str) -> Optional[Path]:
    store = _ensure_token_store(context)
    s = store.get(token)
    return Path(s) if s else None

# Tabla para /list
def fmt_list_table(rows, total: int, shown: int) -> str:
    w_date = 19  # 'YYYY-MM-DD HH:MM:SS'
    w_folder = max(8, min(18, max((len(r[1]) for r in rows), default=8)))
    w_size = 8
    header = f"{'Fecha/Hora':<{w_date}}  {'Carpeta':<{w_folder}}  {'Tamaño':>{w_size}}  Archivo"
    sep = "-" * (w_date + 2 + w_folder + 2 + w_size + 2 + 40)
    lines = ["```", header, sep]
    for d, folder, size, rel in rows:
        lines.append(f"{d:<{w_date}}  {folder:<{w_folder}}  {size:>{w_size}}  {rel}")
    lines.append("```")
    footer = f"Mostrando {shown} de {total} archivo(s)."
    lines.append(footer)
    return "\n".join(lines)
