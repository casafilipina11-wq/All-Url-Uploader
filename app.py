from __future__ import annotations

import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession       # 👈 NUEVO
from aiogram.client.telegram import TelegramAPIServer           # 👈 NUEVO
from aiogram.enums import ParseMode

from config import Settings
from utils.logging_config import setup_logging
from routers.callbacks import router as callbacks_router
from routers.commands import router as commands_router
from routers.gdrive_handler import router as gdrive_router
from routers.intake import router as intake_router
from routers.thumbnails import router as thumbnails_router
from services.cooldown import CooldownManager
from services.request_store import RequestStore
from services.thumbnail_store import ThumbnailStore

# URL pública de tu servidor local de Bot API en Railway.
# Sin barra al final. Aquí es donde el bot enviará los archivos pesados.
LOCAL_BOT_API_URL = "https://telegram-bot-api-production-04501f62.up.railway.app"


def create_dispatcher(settings: Settings) -> Dispatcher:
    dispatcher = Dispatcher()
    dispatcher.include_router(commands_router)
    dispatcher.include_router(thumbnails_router)
    dispatcher.include_router(gdrive_router)
    dispatcher.include_router(intake_router)
    dispatcher.include_router(callbacks_router)
    dispatcher.workflow_data.update(
        settings=settings,
        cooldown=CooldownManager(timeout_seconds=settings.process_max_timeout),
        request_store=RequestStore(settings.requests_dir, settings.work_dir),
        thumbnail_store=ThumbnailStore(settings.thumbnails_dir),
    )
    return dispatcher


async def run() -> None:
    setup_logging()
    settings = Settings.from_env()
    settings.ensure_directories()

    # 1. Construye la sesión apuntando a Railway.
    #    is_local=True le dice a aiogram que confíe en el servidor local
    #    y no aplique el límite de 50 MB del lado del cliente.
    api_server = TelegramAPIServer.from_base(LOCAL_BOT_API_URL, is_local=True)
    session = AiohttpSession(api=api_server)

    # 2. Pasa esa sesión al Bot.
    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
        session=session,  # 👈 NUEVO
    )
    dispatcher = create_dispatcher(settings)

    logging.getLogger(__name__).info(
        "Bot is starting | api_server=%s download_dir=%s requests_dir=%s proxy=%s cooldown=%ss",
        LOCAL_BOT_API_URL,
        settings.download_location,
        settings.requests_dir,
        "enabled" if settings.http_proxy else "disabled",
        settings.process_max_timeout,
    )
    await dispatcher.start_polling(bot)
