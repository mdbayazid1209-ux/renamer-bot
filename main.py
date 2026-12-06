import os
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
TOKEN = os.getenv("BOT_TOKEN")
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("👋 Welcome to File Renamer Bot!\n\nফাইল পাঠাও, আমি নতুন নাম চাইবো, নাম দিলেই নতুন নামে ফেরত দিবো।")
async def get_file(update: Update, context: ContextTypes.DEFAULT_TYPE):
    msg = update.message
    file_obj = msg.document or msg.video or msg.audio or (msg.photo[-1] if msg.photo else None)
    file_name = getattr(file_obj, 'file_name', 'file') or 'file'
    context.user_data['file_id'] = file_obj.file_id
    context.user_data['waiting'] = True
    await msg.reply_text(f"✅ ফাইল পাইছি: {file_name}\n\nএখন নতুন নামটা পাঠাও।")
async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not context.user_data.get('waiting'):
        await update.message.reply_text("আগে একটা ফাইল পাঠাও ভাই!")
        return
    new_name = update.message.text.strip()
    file_id = context.user_data['file_id']
    context.user_data['waiting'] = False
    wait = await update.message.reply_text("⏳ Renaming...")
    file = await context.bot.get_file(file_id)
    os.makedirs("downloads", exist_ok=True)
    path = f"downloads/{new_name}"
    await file.download_to_drive(path)
    await update.message.reply_document(document=open(path, 'rb'), filename=new_name, caption=f"✅ Done! নতুন নাম: {new_name}")
    await wait.delete()
    os.remove(path)
def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.Document.ALL | filters.VIDEO | filters.AUDIO | filters.PHOTO, get_file))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, get_name))
    app.run_polling()
if __name__ == "__main__":
    main()
