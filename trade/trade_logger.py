import pandas as pd
import os
from datetime import datetime
from config import EXCEL_FILE

open_trades = []

# ---------------- LOAD LAST TRADE NUMBER ---------------- #
def get_last_trade_number():
    if os.path.exists(EXCEL_FILE):
        df = pd.read_excel(EXCEL_FILE)
        if len(df) > 0:
            return int(df["TradeNo"].max())
    return 0

trade_number = get_last_trade_number()


# ---------------- LOG TRADE ---------------- #
def log_trade(pair, signal, entry, sl, tp, lot_size):
    global trade_number, open_trades

    trade_number += 1

    data = {
        "TradeNo": trade_number,
        "Pair": pair,
        "Signal": signal,
        "EntryPrice": entry,
        "SL": sl,
        "TP": tp,
        "LotSize": lot_size,
        "Result": "Pending",
        "P/L(INR)": 0,
        "TimeStamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "Status": "Pending"
    }

    open_trades.append(data)

    # save to excel
    if os.path.exists(EXCEL_FILE):
        df = pd.read_excel(EXCEL_FILE)
        df = pd.concat([df, pd.DataFrame([data])], ignore_index=True)
    else:
        df = pd.DataFrame([data])

    df.to_excel(EXCEL_FILE, index=False)

    return trade_number