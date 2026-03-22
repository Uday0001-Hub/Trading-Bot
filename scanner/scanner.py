import asyncio
from config import pairs, CHAT_ID

from strategy.signal_logic import generate_signal
from strategy.risk_management import calculate_trade
from trade.trade_logger import log_trade
from utils.chart import chart


# ---------------- CHECK SYMBOL ---------------- #
async def check_symbol(symbol, app, chat_id):
    df = get_data(symbol)
    if df is None or len(df) < 50:
        return False

    signal = generate_signal(df)

    # ❌ no signal
    if signal is None:
        return False

    # ✅ signal found
    entry, sl, tp, lot = calculate_trade(df, signal)

    img, breakout = chart(df, symbol, sl, tp, signal)
    trade_no = log_trade(symbol, signal, entry, sl, tp, lot)

    text = f"""
🚀 TRADING SIGNAL

TradeNo: {trade_no}
Pair: {symbol}
Signal: {signal}

Entry: {entry:.2f}
SL: {sl:.2f}
TP: {tp:.2f}
"""

    if breakout:
        text += f"\nBreakout: {breakout}"

    with open(img, "rb") as photo:
        await app.bot.send_photo(
            chat_id=chat_id,
            photo=photo,
            caption=text
        )

    return True


# ---------------- SCANNER LOOP ---------------- #
async def scanner(app):
    while True:
        found_signal = False

        for pair in pairs:
            try:
                result = await check_symbol(pair, app, CHAT_ID)
                if result:
                    found_signal = True
            except Exception as e:
                print(f"Error in {pair}: {e}")

        # 🔥 ONLY ONE MESSAGE IF NO SIGNAL
        if not found_signal:
            await app.bot.send_message(
                chat_id=CHAT_ID,
                text="❌ No Signal in market"
            )

        await asyncio.sleep(60)