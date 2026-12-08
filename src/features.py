
import logging 
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt


def load_data(path, index_col, parse_dates):
    data = pd.read_csv(path, index_col=index_col, parse_dates=parse_dates)
    logging.info("data loaded successfully")
    return data

def transformations(data):
        data.loc["2020-03-12",:] = np.nan
        data = data.interpolate('linear')
        cols = ['yahoo_high', 'yahoo_low', 'yahoo_open',
                'binance_high', 'binance_low', 'binance_open',
        'bitcoin_open', 'bitcoin_high',
        'bitcoin_low','bitcoin_close','yahoo_close','binance_close']
        data[cols] = data[cols].pct_change(fill_method=None)

        data = data.dropna()
        return data


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

clean_data = load_data("data/clean_data.csv", index_col='date', parse_dates=True)
transformations(clean_data)