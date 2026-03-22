from indicators.market_structure import trend, liquidity

def generate_signal(df):
    trend_dir = trend(df)
    support, resistance = liquidity(df)

    price = df["close"].iloc[-1]
    prev = df["close"].iloc[-2]

    # breakout confirmation
    if trend_dir == "UP" and prev < resistance and price > resistance:
        return "BUY"

    if trend_dir == "DOWN" and prev > support and price < support:
        return "SELL"

    return None