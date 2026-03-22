import numpy as np

# ---------------- TREND ---------------- #
def trend(df):
    ma = df["close"].rolling(50).mean().iloc[-1]
    price = df["close"].iloc[-1]
    return "UP" if price > ma else "DOWN"


# ---------------- SUPPORT / RESISTANCE ---------------- #
def liquidity(df):
    resistance = df["high"].rolling(20).max().iloc[-1]
    support = df["low"].rolling(20).min().iloc[-1]
    return support, resistance


# ---------------- SWING POINTS ---------------- #
def find_swings(df, window=5):
    highs = df["high"].values
    lows = df["low"].values

    swing_highs = []
    swing_lows = []

    for i in range(window, len(df)-window):
        if highs[i] == max(highs[i-window:i+window]):
            swing_highs.append((i, highs[i]))

        if lows[i] == min(lows[i-window:i+window]):
            swing_lows.append((i, lows[i]))

    return swing_highs, swing_lows


# ---------------- TRENDLINES ---------------- #
def trendlines(df):
    swing_highs, swing_lows = find_swings(df)
    x = np.arange(len(df))

    support_line = None
    resistance_line = None

    if len(swing_lows) >= 2:
        xl = np.array([p[0] for p in swing_lows])
        yl = np.array([p[1] for p in swing_lows])
        slope, intercept = np.polyfit(xl, yl, 1)
        support_line = slope * x + intercept

    if len(swing_highs) >= 2:
        xh = np.array([p[0] for p in swing_highs])
        yh = np.array([p[1] for p in swing_highs])
        slope, intercept = np.polyfit(xh, yh, 1)
        resistance_line = slope * x + intercept

    return support_line, resistance_line


# ---------------- BREAKOUT ---------------- #
def detect_breakout(df, support_line, resistance_line):
    price = df["close"].iloc[-1]

    if resistance_line is not None and price > resistance_line[-1]:
        return "BREAKOUT_UP"

    if support_line is not None and price < support_line[-1]:
        return "BREAKOUT_DOWN"

    return None