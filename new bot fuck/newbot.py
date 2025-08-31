import asyncio
import os
import zipfile
from aiogram import Bot, Dispatcher, types
from aiogram.types import InputFile
from aiogram.utils import executor

API_TOKEN = "8356016140:AAGyGO_qag32WMeJnutoGz5PnewOm8UnM28"

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# Storage for images
user_sessions = {}

@dp.message_handler(content_types=['photo'])
async def handle_photos(message: types.Message):
    user_id = message.from_user.id
    if user_id not in user_sessions:
        user_sessions[user_id] = []

    # Create a folder for user
    folder = f"downloads/{user_id}"
    os.makedirs(folder, exist_ok=True)

    # Save image
    photo = message.photo[-1]  # highest resolution
    file_info = await bot.get_file(photo.file_id)
    file_path = file_info.file_path
    file_name = f"{message.message_id}.jpg"
    saved_path = os.path.join(folder, file_name)

    await bot.download_file(file_path, saved_path)

    # Store path in session
    user_sessions[user_id].append(saved_path)

    await message.reply(f"📷 Saved image for message {message.message_id}")

@dp.message_handler(commands=['done'])
async def done_handler(message: types.Message):
    user_id = message.from_user.id
    if user_id not in user_sessions or not user_sessions[user_id]:
        await message.reply("⚠️ No images uploaded yet.")
        return

    folder = f"downloads/{user_id}"
    zip_filename = f"{folder}/images_{user_id}.zip"

    # Create ZIP
    with zipfile.ZipFile(zip_filename, 'w') as zipf:
        for idx, file_path in enumerate(user_sessions[user_id], 1):
            zipf.write(file_path, os.path.basename(file_path))

    # Send ZIP
    await message.reply_document(InputFile(zip_filename))

    # Clear session
    user_sessions[user_id] = []

if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
