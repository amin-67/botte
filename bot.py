import os
import boto3
from urllib.parse import quote
from pyrogram import Client, filters

# ------------------- المتغيرات البيئية (للأمان) -------------------
# سنقرأ البيانات من إعدادات هيروكو (Config Vars) بدلاً من كتابتها في الكود مباشرة
API_ID = int(os.environ.get("API_ID", "12345"))
API_HASH = os.environ.get("API_HASH", "")
BOT_TOKEN = os.environ.get("BOT_TOKEN", "")

R2_ACCOUNT_ID = os.environ.get("R2_ACCOUNT_ID", "")
R2_ACCESS_KEY_ID = os.environ.get("R2_ACCESS_KEY_ID", "")
R2_SECRET_ACCESS_KEY = os.environ.get("R2_SECRET_ACCESS_KEY", "")
R2_BUCKET_NAME = os.environ.get("R2_BUCKET_NAME", "elmotamayizun-books")
R2_DOMAIN = os.environ.get("R2_DOMAIN", "https://s3cond7ry.me")

# ------------------- الإعدادات -------------------

s3_client = boto3.client(
    's3',
    endpoint_url=f'https://{R2_ACCOUNT_ID}.r2.cloudflarestorage.com',
    aws_access_key_id=R2_ACCESS_KEY_ID,
    aws_secret_access_key=R2_SECRET_ACCESS_KEY
)

app = Client("heroku_bot", api_id=API_ID, api_hash=API_HASH, bot_token=BOT_TOKEN)

print("✅ البوت يعمل الآن على هيروكو...")

@app.on_message(filters.document | filters.video | filters.audio)
async def upload_handler(client, message):
    status_msg = await message.reply_text(f"⏳ **بدأ العمل:** `{message.document.file_name}`")
    file_path = None
    
    try:
        # 1. التحميل (Download)
        await status_msg.edit_text("📥 جاري التحميل إلى السيرفر...")
        file_path = await message.download()
        
        original_filename = message.document.file_name
        
        # 2. الرفع (Upload)
        await status_msg.edit_text("🚀 جاري الرفع إلى موقعك...")
        
        with open(file_path, 'rb') as f:
            s3_client.upload_fileobj(
                f,
                R2_BUCKET_NAME,
                original_filename,
                ExtraArgs={'ContentType': message.document.mime_type}
            )

        # 3. الرابط
        safe_filename = quote(original_filename)
        final_link = f"{R2_DOMAIN}/{safe_filename}"
        
        await status_msg.edit_text(
            f"✅ **تم الرفع!**\n\n"
            f"📚 الكتاب: `{original_filename}`\n"
            f"🔗 الرابط: {final_link}\n\n"
            f"💡 (حجم الملف أقل من 300 ميجا - تم بنجاح)"
        )

    except Exception as e:
        await status_msg.edit_text(f"❌ خطأ: {str(e)}")
    
    finally:
        # تنظيف المساحة فوراً
        if file_path and os.path.exists(file_path):
            os.remove(file_path)

if __name__ == "__main__":
    app.run()
