import asyncio
import logging
import os
import uuid
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, ContextTypes, filters
from langgraph.types import Command
from langgraph.errors import GraphRecursionError
from dotenv import load_dotenv

load_dotenv()
logging.basicConfig(level=logging.INFO,format="%(asctime)s %(levelname)s %(message)s",handlers=[logging.FileHandler("gymnex.log",encoding="utf-8"),logging.StreamHandler()])
logging.getLogger("httpx").setLevel(logging.WARNING)
from team import graph
from tools import PLANS

log=logging.getLogger("gymnex")
BOT_TOKEN=os.getenv("TELEGRAM_BOT_TOKEN","")
OWNER_CHAT_ID=os.getenv("OWNER_CHAT_ID","")
pending={}

def run_team(payload,thread_id):
    config={"configurable":{"thread_id":thread_id},"recursion_limit":12}
    return graph.invoke(payload,config)

async def start(update: Update,context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Welcome to GYMNEX AI. Ask about membership plans, gym hours or gym policies. For membership registration, share your name, email, phone, plan and fitness goal.")

async def menu(update: Update,context: ContextTypes.DEFAULT_TYPE):
    lines=["GYMNEX AI — Demo Membership Plans:"]
    for name,plan in PLANS.items(): lines.append(f"• {name.title()}: Rs {plan['price']} / {plan['days']} days")
    await update.message.reply_text("\n".join(lines))

async def myid(update: Update,context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(f"Your Telegram chat ID is {update.effective_chat.id}. Share it with the system administrator only if needed for setup.")

async def on_message(update: Update,context: ContextTypes.DEFAULT_TYPE):
    chat_id=update.effective_chat.id
    message=(update.message.text or "").strip()
    thread_id=str(uuid.uuid4())
    caller_role="owner" if OWNER_CHAT_ID and str(chat_id)==OWNER_CHAT_ID else "member"
    # Never trust 'Owner:' text from a Telegram user; caller_role comes from configured chat ID.
    if message.lower().startswith("owner:") and caller_role!="owner":
        message=message.split(":",1)[1].strip()
    if caller_role=="owner" and message.lower().startswith("owner:"):
        message=message.split(":",1)[1].strip()
    log.info("telegram request received; role=%s",caller_role)
    try:
        result=await asyncio.to_thread(run_team,{"message":message,"done":[],"caller_role":caller_role},thread_id)
    except GraphRecursionError:
        await update.message.reply_text("The request took too many processing steps. No operation was confirmed; please try again later.")
        return
    except Exception as exc:
        log.exception("Telegram request failed")
        await update.message.reply_text(f"Sorry, the request failed ({type(exc).__name__}). Please try again later.")
        return
    if "__interrupt__" in result:
        if not OWNER_CHAT_ID:
            await update.message.reply_text("Owner approval is not configured. The request has not been saved.")
            return
        member=result["__interrupt__"][0].value["member"]
        pending[thread_id]=chat_id
        keyboard=InlineKeyboardMarkup([[InlineKeyboardButton("Approve",callback_data=f"yes|{thread_id}"),InlineKeyboardButton("Decline",callback_data=f"no|{thread_id}")]])
        await context.bot.send_message(int(OWNER_CHAT_ID),f"GYMNEX demo member request: {member['name']} | {member['plan']} | Rs {member['total']} | Goal: {member['fitness_goal']}",reply_markup=keyboard)
        await update.message.reply_text("Your membership request was sent to the Owner for approval. It is not registered yet.")
        return
    await update.message.reply_text(result.get("reply","Thanks. Please contact the gym team if you need further help."))

async def on_button(update: Update,context: ContextTypes.DEFAULT_TYPE):
    query=update.callback_query
    await query.answer()
    if not OWNER_CHAT_ID or str(query.from_user.id)!=OWNER_CHAT_ID:
        await query.answer("Only the configured Owner can approve this request.",show_alert=True)
        return
    try:
        answer,thread_id=query.data.split("|",1)
    except ValueError:
        await query.edit_message_text("Invalid approval request.")
        return
    customer=pending.pop(thread_id,None)
    if customer is None:
        await query.edit_message_text("This request was already handled or has expired.")
        return
    try:
        result=await asyncio.to_thread(run_team,Command(resume=answer),thread_id)
        await query.edit_message_text(query.message.text+("\nApproved" if answer=="yes" else "\nDeclined"))
        await context.bot.send_message(customer,result.get("reply","The request has been processed."))
    except Exception as exc:
        log.exception("Approval resume failed")
        await context.bot.send_message(customer,f"The approval could not be completed ({type(exc).__name__}). No success is being reported.")

async def main_async():
    if not BOT_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN is missing from .env")
    app=Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start",start))
    app.add_handler(CommandHandler("menu",menu))
    app.add_handler(CommandHandler("myid",myid))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND,on_message))
    await app.initialize(); await app.start(); await app.updater.start_polling()
    log.info("GYMNEX Telegram bot started")
    try:
        await asyncio.Event().wait()
    finally:
        await app.updater.stop(); await app.stop(); await app.shutdown()

if __name__=="__main__":
    asyncio.run(main_async())
