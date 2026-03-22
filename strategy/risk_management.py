from config import ACCOUNT_BALANCE, RISK_PER_TRADE

def calculate_trade(df, signal):
    price = df["close"].iloc[-1]
    atr = (df["high"]-df["low"]).rolling(14).mean().iloc[-1]

    if signal=="BUY":
        sl = price - atr
        tp = price + atr*3
    else:
        sl = price + atr
        tp = price - atr*3

    risk_amount = ACCOUNT_BALANCE * RISK_PER_TRADE
    lot_size = risk_amount / abs(price - sl)

    return price, sl, tp, lot_size