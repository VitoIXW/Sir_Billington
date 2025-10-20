from telegram.ext import ApplicationBuilder, CommandHandler, MessageHandler, CallbackQueryHandler, filters

from .config import BOT_TOKEN, logger
from .handlers.save import photo_handler, save_button_handler, text_handler
from .handlers.browse import browse_command, browse_button_handler
from .handlers.listcmd import list_command
from .handlers.common import id_command, start_command, help_command

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN no establecido (.env)")

    app = ApplicationBuilder().token(BOT_TOKEN).build()

    # Comandos
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("list", list_command))
    app.add_handler(CommandHandler("browse", browse_command))
    app.add_handler(CommandHandler("carpetas", browse_command))  # alias
    app.add_handler(CommandHandler("id", id_command))

    # Handlers de mensajes
    app.add_handler(MessageHandler(filters.PHOTO & ~filters.COMMAND, photo_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_handler))

    # Botones (dividimos por patrón)
    app.add_handler(CallbackQueryHandler(save_button_handler, pattern=r"^(folders|back|save|new)\b"))
    app.add_handler(CallbackQueryHandler(browse_button_handler, pattern=r"^(bfolders|bfolder|bfile)\b"))

    logger.info("DonReciBot arrancando...")
    app.run_polling(
        allowed_updates=["message", "callback_query"],
        timeout=30,
        poll_interval=0.0
    )

if __name__ == "__main__":
    main()
