
import os
import asyncio
import tempfile
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, FSInputFile

TOKEN = os.getenv("BOT_TOKEN")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is missing!")

bot = Bot(token=TOKEN)
dp = Dispatcher()

MAX_SIZE = 49 * 1024 * 1024

ALLOWED_DOMAINS = {
    "instagram.com", "instagr.am",
    "tiktok.com",
    "youtube.com", "youtu.be",
    "facebook.com", "fb.watch",
    "pinterest.com", "pin.it"
}


def valid_url(url):
    try:
        parsed = urlparse(url.strip())

        if parsed.scheme not in ("http", "https"):
            return False

        host = (parsed.hostname or "").lower()

        return any(
            host == domain or host.endswith("." + domain)
            for domain in ALLOWED_DOMAINS
        )
    except Exception:
        return False


def download_video(url, folder):
    options = {
        "format": "best[ext=mp4]/best",
        "outtmpl": str(Path(folder) / "video.%(ext)s"),
        "noplaylist": True,
        "max_filesize": MAX_SIZE,
        "merge_output_format": "mp4",
        "quiet": True,
        "no_warnings": True,
        "socket_timeout": 30,
        "retries": 2,
    }

    with yt_dlp.YoutubeDL(options) as ydl:
        ydl.download([url])

    files = [
        p for p in Path(folder).glob("video.*")
        if p.is_file() and not p.name.endswith(".part")
    ]

    if not files:
        raise RuntimeError("Video topilmadi.")

    video = files[0]

    if video.stat().st_size > MAX_SIZE:
        raise RuntimeError("Video hajmi juda katta.")

    return video


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Assalomu alaykum!\n\n"
        "Men Rustsave video yuklovchi botman.\n\n"
        "📥 Video havolasini yuboring.\n"
        "Qo'llab-quvvatlanadigan platformalar:\n"
        "• Instagram\n"
        "• TikTok\n"
        "• YouTube\n"
        "• Facebook\n"
        "• Pinterest\n\n"
        "Faqat ochiq va yuklashga ruxsat berilgan "
        "videolarni yuboring."
    )


@dp.message(F.text)
async def handle_link(message: Message):
    url = message.text.strip()

    if not valid_url(url):
        await message.answer(
            "❌ Havola noto‘g‘ri yoki platforma "
            "hozircha qo‘llab-quvvatlanmaydi."
        )
        return

    status = await message.answer("⏳ Video yuklanmoqda...")

    try:
        with tempfile.TemporaryDirectory() as folder:
            video_path = await asyncio.to_thread(
                download_video, url, folder
            )

            await status.edit_text("📤 Video Telegramga yuborilmoqda...")

            await message.answer_video(
                video=FSInputFile(str(video_path)),
                caption="✅ Rustsave orqali yuklandi!"
            )

        await status.delete()

    except Exception:
        await status.edit_text(
            "❌ Videoni yuklab bo‘lmadi.\n\n"
            "Sabablar:\n"
            "• Video yopiq yoki mavjud emas.\n"
            "• Platforma yuklashni cheklagan.\n"
            "• Video hajmi juda katta.\n"
            "• Havola qo‘llab-quvvatlanmaydi."
        )


async def main():
    print("Rustsave ishga tushdi!")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
