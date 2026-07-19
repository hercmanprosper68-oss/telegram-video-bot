import os
from telegram import Update
from telegram.ext import Application, MessageHandler, ContextTypes, filters
import yt_dlp

BOT_TOKEN=os.environ["BOT_TOKEN"]

async def handle(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url=(update.message.text or "").strip()
    if not url.startswith("http"):
        await update.message.reply_text("Hãy gửi một link video.")
        return
    await update.message.reply_text("⏬ Đang tải...")
    opts={
        "format":"bv*+ba/b",
        "merge_output_format":"mp4",
        "outtmpl":"downloads/%(id)s.%(ext)s",
        "noplaylist":True,
        "quiet":True
    }
    os.makedirs("downloads",exist_ok=True)
    try:
        with yt_dlp.YoutubeDL(opts) as ydl:
            info=ydl.extract_info(url,download=True)
            file=ydl.prepare_filename(info)
            if not file.endswith(".mp4"):
                mp4=os.path.splitext(file)[0]+".mp4"
                if os.path.exists(mp4):
                    file=mp4
            title=info.get("title","Video")
        with open(file,"rb") as f:
            await update.message.reply_video(video=f,caption=title)
        os.remove(file)
    except Exception as e:
        await update.message.reply_text(f"❌ Lỗi: {e}")

app=Application.builder().token(BOT_TOKEN).build()
app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,handle))
app.run_polling()
