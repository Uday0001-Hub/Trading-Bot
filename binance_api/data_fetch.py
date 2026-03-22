import requests
import pandas as pd

def get_data(symbol):
    url = "https://api.binance.com/api/v3/klines"

    params = {
        "symbol": symbol,
        "interval": "5m",
        "limit": 200
    }

    try:
        res = requests.get(url, params=params)
        data = res.json()

        df = pd.DataFrame(data, columns=[
            "time","open","high","low","close","volume",
            "close_time","qav","num_trades","taker_base","taker_quote","ignore"
        ])

        df["time"] = pd.to_datetime(df["time"], unit="ms")

        for col in ["open","high","low","close","volume"]:
            df[col] = df[col].astype(float)

        return df[["time","open","high","low","close","volume"]]

    except:
        return None