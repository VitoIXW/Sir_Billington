import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# Zona horaria
try:
    from zoneinfo import ZoneInfo
    TZ = ZoneInfo("Europe/Madrid")
except Exception:
    TZ = None

# Carga .env
load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
DATA_DIR = Path(os.getenv("DATA_DIR", "/data/receipts"))
ALLOWED_USER_ID = os.getenv("ALLOWED_USER_ID")  # obligatorio para uso único

# Estructura de carpetas base
DATA_DIR.mkdir(parents=True, exist_ok=True)
(DATA_DIR / "unknown").mkdir(exist_ok=True)
(DATA_DIR / "tmp").mkdir(exist_ok=True)

# Logging
logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
logger = logging.getLogger("DonReciBot-lite")

# Reducir ruido de librerías
# logging.getLogger("httpx").setLevel(logging.WARNING)
# logging.getLogger("telegram").setLevel(logging.WARNING)
# logging.getLogger("apscheduler").setLevel(logging.WARNING)
