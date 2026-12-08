import re
from aiogram import Router, types
from aiogram.filters import Command

router = Router()

@router.message(Command("gdrive"))
async def convert_gdrive_link(message: types.Message):
    # El comando se usa así: /gdrive https://drive.google.com/file/d/ID_DEL_ARCHIVO/view?usp=sharing
    partes = message.text.split(maxsplit=1)
    if len(partes) < 2:
        await message.reply("Uso correcto: `/gdrive <enlace_de_google_drive>`", parse_mode="Markdown")
        return

    enlace_original = partes[1].strip()

    # Expresión regular para extraer el ID del archivo de Drive
    match = re.search(r"/file/d/([a-zA-Z0-9_-]+)", enlace_original)
    if not match:
        await message.reply("No pude extraer el ID del archivo. Asegúrate de que sea un enlace de Google Drive válido.")
        return

    file_id = match.group(1)
    enlace_directo = f"https://drive.google.com/uc?export=download&id={file_id}"

    # Enviamos el enlace directo al chat.
    # A partir de aquí, el bot debería procesarlo como cualquier otro enlace directo.
    await message.reply(
        f"Enlace directo generado:\n`{enlace_directo}`\n\n"
        "Ahora puedes enviar ese enlace al bot para que lo descargue y suba a Telegram.",
        parse_mode="Markdown"
    )
