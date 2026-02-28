import os
from pathlib import Path
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes,ConversationHandler,CallbackQueryHandler
from telegram import InlineKeyboardButton, InlineKeyboardMarkup,Message
import dotenv
from Mill import new_user,load_data,encrypt,decrypt,validate
dotenv.load_dotenv()
import datetime
import asyncio

id =None

TOKEN = os.getenv("FP_TOKEN")


logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

ASK_CODE = 0



async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
   user = update.effective_chat.id # pyright: ignore[reportOptionalMemberAccess]
   #Checks if a new user by checking for a directory in that id
   if str(user) in os.listdir(os.getcwd()):
     logger.info(f"Folder already exists for {user}")
     await context.bot.send_message(text="Welcome Back!Your files are safe with us..",chat_id=user)
     
   else:
     welcome_message = (
        "👋 Hello! I’m *Filepurse Bot*.\n\n"
        "A *Mini-Cloud Service*."
        "📂 I can safely receive your *documents, photos, and videos*, "
        "store them in your personal folder, and help you access them later, not just from this device but from any device through us.\n\n"
        "But keep a watch on the file size. *File_size>20 = Instantly Rejected* \n"
        "Because of limited encryption and capcity,use this for non-sensitive small files only.!\n"
        "✅ *Commands:*\n"
        "- /start → Begin or reset your storage\n"
        "- /cancel → Stop the current conversation\n\n"
        "Send me a file to get started 🚀"
    )

     await update.message.reply_text(welcome_message, parse_mode="Markdown")
     await update.message.reply_text("Enter Your secret code with which you will access your files.")# pyright: ignore[reportOptionalMemberAccess]
     await update.message.reply_text("Minimum no of characters:4, Maximum:6, mix of letters and numbers, no special characters ")
     return ASK_CODE 
 
   
  
  

async def ask_code(update: Update, context: ContextTypes.DEFAULT_TYPE):
   code = update.message.text.strip() # pyright: ignore[reportOptionalMemberAccess]
   if not validate(code):
       await update.message.reply_text("Code is not valid.4<=length<=6.Try again")
       return ASK_CODE
   id =  update.effective_chat.id
   data = load_data()
   for key in data:
      if data[key]==code:
         await context.bot.send_message(text="The code is already taken. Try another",chat_id=id)
         return ASK_CODE
   
   
   new_user(id,code)
   #Instructions to be sent
   await context.bot.send_message(chat_id=id, text ="Your code is set.")
   await context.bot.send_message(text="You can now send me files!",chat_id=id)
   await context.bot.send_message(text="To access your files : /ret <your_code>",chat_id=id)
   
   id = str(id)
   uni_code = id[len(id)-2:]
   await context.bot.send_message(text=f"To access files from another device : /unicode {uni_code}<your_code>",chat_id=id)
   return ConversationHandler.END

   
async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    return ConversationHandler.END

async def unicode(update: Update, context: ContextTypes.DEFAULT_TYPE):
       id =update.effective_chat.id
       input_ = update.message.text.replace("/unicode","").strip()
       data = load_data()
       logger.info(input_)
         
       for key in data:
           code = key[len(key)-2:]+data[key]

           if code==input_:
               await update.message.reply_text("Code matched!")
              
               files = os.listdir(str(key))  # ["report.pdf", "photo.jpg", "video.mp4"]
            
               if len(files)==1:
                 await context.bot.send_message(text="No files stored",chat_id=id)
                 return
               id = key 
               keyboard = [
                    [InlineKeyboardButton(f, callback_data=f"{f},{id}")] for f in files if not "key.key" in f
                ]
               reply_markup = InlineKeyboardMarkup(keyboard)
               await update.message.reply_text("📂 Choose a file:", reply_markup=reply_markup)
               return
           
       
       await update.message.reply_text("Code does not match with any user")
       
       



async def show_files(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Example: files in user folder
    code = update.message.text.replace("/ret","")
    id = update.effective_chat.id
    data = load_data()
    if data.get(str(id)) == str(code.strip()):
        await context.bot.send_message(text="The code is correct.",chat_id=id)
        
        files = os.listdir(str(id))  # ["report.pdf", "photo.jpg", "video.mp4"]
        if len(files)==1:
            await context.bot.send_message(text="No files stored",chat_id=id)
            return
        # Build buttons
        keyboard = [
            [InlineKeyboardButton(f, callback_data=f)] for f in files if not "key.key" in f
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)

        await update.message.reply_text("📂 Choose a file:", reply_markup=reply_markup)
    else:
     await context.bot.send_message(text="Wrong code",chat_id=id)


async def retrieve(update: Update, context: ContextTypes.DEFAULT_TYPE,id = None):
            
            curr_id = update.effective_chat.id
            data  = update.callback_query
            await data.answer()
            await data.delete_message()
            if "," in data.data:
                data = data.data.split(",")
                file_name = data[0]
                id = data[1]
            else:
                file_name = data.data
                id = curr_id

            decrypt(file_name,id)
            try:
             with open(f"dump/{file_name}","rb") as f:
              await context.bot.send_document(document=f, chat_id=curr_id) 
             os.remove(f"dump/{file_name}")
            except ValueError as e:
                await context.bot.send_message(text = "Upload failed. try again after some time",chat_id=id)
                if os.path.exists(f"dump/{file}"):
                 os.remove(f"dump/{file_name}")


async def send_temp_message(update, context, text: str, delay: int = 5) -> Message:
    """
    Sends a temporary message and deletes it after `delay` seconds.
    Returns the Message object so you can delete earlier if needed.
    """
    msg = await update.message.reply_text(text)
    await asyncio.sleep(delay)
    try:
        await msg.delete()
    except Exception as e:
        print(f"Could not delete message: {e}")


async def handle_file(update: Update, context: ContextTypes.DEFAULT_TYPE):

    id =  update.effective_chat.id
    msg = update.message
    file_id, file_name = None, None
    timestamp = datetime.datetime.today().strftime("%d_%m_%y_%H_%M_%S")
    if msg.document:
        file_id = msg.document.file_id
        file_name = msg.document.file_name
    elif msg.photo:
        file_id = msg.photo[-1].file_id
        file_name = f"{timestamp}.jpg"
    elif msg.video:
        file_id = msg.video.file_id
        file_name = msg.video.file_name or f"{timestamp}.mp4"
    elif msg.audio:
        file_id = msg.audio.file_id
        file_name = msg.audio.file_name or f"{timestamp}.mp3"
    elif msg.voice:
        file_id = msg.voice.file_id
        file_name = f"{timestamp}.ogg"
    elif msg.animation:
        file_id = msg.animation.file_id
        file_name = msg.animation.file_name or f"{timestamp}.gif"
    elif msg.sticker:
        file_id = msg.sticker.file_id
        file_name = f"{timestamp}.webp"
        
    await send_temp_message(update,context, "Please wait...", 2)
    if file_id:
     try:
        file_path = f"{os.getcwd()}/{id}/{file_name}"
        tg_file = await context.bot.get_file(file_id)
        await tg_file.download_to_drive(file_path)
        encrypt(file_path,id)
        await msg.reply_text(f"File stored!Its safe with us")
     except Exception:
        await context.bot.send_message(text="Upload failed.The file must be over 20 mb.If not kindly try again",chat_id=id)



if __name__== "__main__":
    app =Application.builder().token(TOKEN).build()
    
    conv_handler =ConversationHandler(
    entry_points=[CommandHandler("start", start)],
    states={
        
        ASK_CODE:[MessageHandler(filters.TEXT & ~filters.COMMAND, ask_code)],
       
    },
 fallbacks=[CommandHandler("cancel", cancel)],
)
    app.add_handler(MessageHandler(filters.ATTACHMENT, handle_file))
    app.add_handler(CommandHandler("ret",show_files))
    app.add_handler(conv_handler)
    app.add_handler(CallbackQueryHandler(retrieve))
    app.add_handler(CommandHandler("unicode",unicode))
    app.run_polling()