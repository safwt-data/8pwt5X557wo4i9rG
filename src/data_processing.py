

import logging 
import pandas as pd
import numpy as np
import yfinance as yf
import binance as b
from binance.client import Client

data_1 = yf.download(
    "BTC-USD",
    start="2016-01-01",
    end="2026-11-01",
    interval="1d",
)

data_1.columns = data_1.columns.get_level_values(0)
data_1 = data_1.rename_axis("Date")
logging.info("Loading API from Yahoo")


client = Client()
candles = client.get_historical_klines(
    "BTCUSDT",
    "1d",
    start_str="2016-01-01",
    end_str="2026-11-27",
)
logging.info("Loading API from Binance")

def load_data(candles):
    data_2 = pd.DataFrame(
        [row[:5] + [row[7]] for row in candles],
        columns=["Date","Open","High","Low","Close","Volume"]
    )
    # convert to datetime set ms to get better date representation
    data_2["Date"] = pd.to_datetime(data_2["Date"], unit="ms")
    # rearrange the columns order for merging
    data_2 = data_2[["Date", "Close", "High", "Low", "Open", "Volume"]]
    # to not see the normal index like 1 to 100 for example
    data_2 = data_2.set_index("Date")
    logging.info("Setting the index and getting the columns")
    return data_2

data_2 = load_data(candles)


def load_data_3(path):
    data_3 = pd.read_csv(path)
    data_3 = data_3.rename(columns={"Price": "Close"})
    data_3["Date"] = pd.to_datetime(data_3["Date"])
    logging.info("Loading CSV file from Coinbase")
    return data_3

data_3 = load_data_3("data/bitcoin_historical_data.csv")


def merging_structuring_data(data_1, data_2, data_3, how):
    yahoo_binance = data_1.merge(data_2, on="Date", how=how, suffixes=("_Yahoo", "_Binance"))
    all_data = yahoo_binance.merge(data_3, on="Date", how=how)
    all_data = all_data.rename(columns={'Close':'Bitcoin_Close','Open':'Bitcoin_Open',
                                        'High':'Bitcoin_High', 'Low':'Bitcoin_Low', 'Vol.':'Bitcoin_Volume'})
    all_data.columns = all_data.columns.str.lower()
    all_data = all_data.set_index("date")
    columns = ['high_yahoo', 'low_yahoo', 'open_yahoo', 'close_yahoo',
               'high_binance', 'low_binance', 'close_binance', 'open_binance',
               'volume_binance']
    all_data[columns] = all_data[columns].astype("float64").round(1)

    def convert_volume(value):

        if pd.isna(value):
            return value
        value = str(value).strip().upper()

        if value.endswith("K"):
            return float(value[:-1]) * 1_000
        elif value.endswith("M"):
            return float(value[:-1]) * 1_000_000
        elif value.endswith("B"):
            return float(value[:-1]) * 1_000_000_000

        return float(value)

    all_data['bitcoin_volume'] = all_data['bitcoin_volume'].apply(convert_volume)
    all_data = all_data.rename(columns={
    "close_binance": "binance_close",
    "open_binance": "binance_open",
    "low_binance": "binance_low",
    "high_binance": "binance_high",
    "volume_binance": "binance_volume",
    "close_yahoo": "yahoo_close",
    "open_yahoo": "yahoo_open",
    "low_yahoo": "yahoo_low",
    "high_yahoo": "yahoo_high",
    "volume_yahoo": "yahoo_volume"
})
    return all_data

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

data_1 = yf.download(
    "BTC-USD",
    start="2016-01-01",
    end="2026-11-01",
    interval="1d",
)

data_1.columns = data_1.columns.get_level_values(0)
data_1 = data_1.rename_axis("Date")
logging.info("Loading API from Yahoo")

client = Client()
candles = client.get_historical_klines(
    "BTCUSDT",
    "1d",
    start_str="2016-01-01",
    end_str="2026-11-27",
)
logging.info("Loading API from Binance")

data_2 = load_data(candles)
data_3 = load_data_3("data/bitcoin_historical_data.csv")

clean_data = merging_structuring_data(data_1, data_2, data_3, "inner")
complete_data_with_missing_vals = merging_structuring_data(data_1, data_2, data_3, "outer")

clean_data.to_csv("data/clean_data.csv")
complete_data_with_missing_vals.to_csv("data/complete_data_with_missing_vals.csv")