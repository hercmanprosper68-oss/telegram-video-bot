import os
import glob
import yt_dlp
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters

BOT_TOKEN = os.environ.get("BOT_TOKEN")
if not BOT_TOKEN:
    raise RuntimeError("Set BOT_TOKEN environment variable first.")

async def download(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = (update.message.text or "").strip()

    if "tiktok.com" not in url and "vt.tiktok.com" not in url:
        await update.message.reply_text("Hiện bot chỉ hỗ trợ TikTok.")
        return

    await update.message.reply_text("⏬ Đang tải video...")

    os.makedirs("downloads", exist_ok=True)

    opts = {
        "outtmpl": "downloads/%(id)s.%(ext)s",
        "format": "best",
        "merge_output_format": "mp4",
        "noplaylist": True,
        "quiet": True,
    }

    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=True)

        files = sorted(glob.glob("downloads/*"), key=os.path.getmtime)
        if not files:
            await update.message.reply_text("Không tìm thấy file video.")
            return

        video_file = files[-1]

        with open(video_file, "rb") as f:
            await update.message.reply_video(
                video=f,
                caption=info.get("title", "TikTok Video")
            )

        os.remove(video_file)

    except Exception as e:
        await update.message.reply_text(f"Lỗi tải video:\n{e}")

app = Application.builder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, download))

print("Bot đang chạy...")
app.run_polling()
