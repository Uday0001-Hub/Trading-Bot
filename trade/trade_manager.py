from trade.trade_logger import open_trades
from config import CHAT_ID

# ---------------- CLOSE TRADE ---------------- #
def close_trade(trade, exit_price):
    trade["Status"] = "Closed"

    if trade["Signal"] == "BUY":
        trade["Result"] = "Success" if exit_price >= trade["TP"] else "Loss"
        trade["P/L(INR)"] = (exit_price - trade["EntryPrice"]) * trade["LotSize"]
    else:
        trade["Result"] = "Success" if exit_price <= trade["TP"] else "Loss"
        trade["P/L(INR)"] = (trade["EntryPrice"] - exit_price) * trade["LotSize"]


# ---------------- TELEGRAM NOTIFY ---------------- #
async def notify_close(app, trade):
    text = f"""
TRADE CLOSED

TradeNo: {trade['TradeNo']}
Pair: {trade['Pair']}
Signal: {trade['Signal']}

Entry: {trade['EntryPrice']:.2f}
Exit: {trade['ExitPrice']:.2f}

Result: {trade['Result']}
P/L: {trade['P/L(INR)']:.2f} INR
"""

    await app.bot.send_message(chat_id=CHAT_ID, text=text)


# ---------------- CHECK OPEN TRADES ---------------- #
async def check_open_trades(app):
    global open_trades

    for trade in open_trades[:]:
        df = get_data(trade["Pair"])
        if df is None or len(df) == 0:
            continue

        last_price = df["close"].iloc[-1]

        closed = False

        if trade["Signal"] == "BUY":
            if last_price >= trade["TP"] or last_price <= trade["SL"]:
                closed = True

        elif trade["Signal"] == "SELL":
            if last_price <= trade["TP"] or last_price >= trade["SL"]:
                closed = True

        if closed:
            trade["ExitPrice"] = last_price
            close_trade(trade, last_price)

            # 🔥 TELEGRAM MESSAGE
            await notify_close(app, trade)

            open_trades.remove(trade)