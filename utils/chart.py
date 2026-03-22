import mplfinance as mpf
from indicators.market_structure import liquidity, trendlines, detect_breakout

def chart(df, symbol, sl, tp, signal=None):
    file = f"{symbol}.png"

    support, resistance = liquidity(df)

    # trendlines
    support_line, resistance_line = trendlines(df)

    apds = []

    # add support trendline
    if support_line is not None:
        apds.append(mpf.make_addplot(support_line, color='green'))

    # add resistance trendline
    if resistance_line is not None:
        apds.append(mpf.make_addplot(resistance_line, color='red'))

    # breakout detection
    breakout = detect_breakout(df, support_line, resistance_line)

    # entry marker
    markers = None
    if signal:
        price = df["close"].iloc[-1]
        markers = [price]

        apds.append(
            mpf.make_addplot(
                df["close"].copy().apply(lambda x: price if x==price else None),
                type='scatter',
                markersize=100,
                marker='^' if signal=="BUY" else 'v'
            )
        )

    mpf.plot(
        df.set_index("time"),
        type="candle",
        style="tradingview",
        hlines=dict(
            hlines=[sl, tp, support, resistance],
            colors=["red","green","orange","orange"]
        ),
        addplot=apds,
        savefig=file
    )

    return file, breakout