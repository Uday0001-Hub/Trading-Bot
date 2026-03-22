from telegram.ext import ApplicationBuilder, CommandHandler
from config import TELEGRAM_TOKEN, CHAT_ID, pairs
from scanner.scanner import scanner, check_symbol
import asyncio

from trade.trade_logger import open_trades
from trade.trade_manager import close_trade
from binance_api.data_fetch import get_data
from utils.chart import chart
from strategy.risk_management import calculate_trade


# ---------------- COMMAND FUNCTIONS ---------------- #

async def start(update, context):
    await update.message.reply_text("🚀 Bot Started")

async def status(update, context):
    await update.message.reply_text("📊 Bot Running")


# ---------------- SCANNER CONTROL ---------------- #

scanner_running = False

async def startscan(update, context):
    global scanner_running
    scanner_running = True
    await update.message.reply_text("▶️ Auto Scan Started")

async def stopscan(update, context):
    global scanner_running
    scanner_running = False
    await update.message.reply_text("⏸ Scanner Stopped")


# ---------------- SIGNAL ---------------- #

async def signal(update, context):
    await update.message.reply_text("🔍 Scanning...")

    if context.args:
        pair = context.args[0].upper()
        await check_symbol(pair, context.application, update.effective_chat.id)
    else:
        for pair in pairs:
            await check_symbol(pair, context.application, update.effective_chat.id)


# ---------------- CHART ---------------- #

async def chart_cmd(update, context):
    if not context.args:
        await update.message.reply_text("Usage: /chart BTCUSDT")
        return

    pair = context.args[0].upper()

    df = get_data(pair)
    if df is None:
        await update.message.reply_text("Invalid pair")
        return

    entry, sl, tp, lot = calculate_trade(df, "BUY")
    img, _ = chart(df, pair, sl, tp, "BUY")

    with open(img, "rb") as photo:
        await update.message.reply_photo(photo=photo)


# ---------------- STOP TRADE ---------------- #

async def stoptrade(update, context):
    if len(open_trades) == 0:
        await update.message.reply_text("No open trades.")
        return

    closed = 0

    for trade in open_trades[:]:
        df = get_data(trade["Pair"])
        if df is None or len(df) == 0:
            continue

        last_price = df["close"].iloc[-1]

        trade["ExitPrice"] = last_price
        close_trade(trade, last_price)

        open_trades.remove(trade)
        closed += 1

    await update.message.reply_text(f"❌ Closed {closed} trades.")


# ---------------- OPEN TRADES ---------------- #

async def opentrades_cmd(update, context):
    if len(open_trades) == 0:
        await update.message.reply_text("No open trades.")
        return

    text = "📊 Open Trades:\n"

    for t in open_trades:
        text += f"""
TradeNo: {t['TradeNo']}
Pair: {t['Pair']}
Signal: {t['Signal']}
Entry: {t['EntryPrice']:.2f}
SL: {t['SL']:.2f}
TP: {t['TP']:.2f}
"""

    await update.message.reply_text(text)


# ---------------- PNL ---------------- #

async def pnl_cmd(update, context):
    total = 0
    for t in open_trades:
        total += t.get("P/L(INR)", 0)

    await update.message.reply_text(f"💰 Total PnL: {total:.2f} INR")


# ---------------- MAIN ---------------- #

def run_bot():
    app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("startscan", startscan))
    app.add_handler(CommandHandler("stopscan", stopscan))
    app.add_handler(CommandHandler("stoptrade", stoptrade))
    app.add_handler(CommandHandler("signal", signal))
    app.add_handler(CommandHandler("chart", chart_cmd))
    app.add_handler(CommandHandler("opentrades", opentrades_cmd))
    app.add_handler(CommandHandler("pnl", pnl_cmd))

    loop = asyncio.get_event_loop()
    loop.create_task(scanner(app))

    print("Bot Running...")
    app.run_polling()