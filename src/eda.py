import logging 
import pandas as pd
import numpy as np
import seaborn as sns
import matplotlib.pyplot as plt
import statsmodels.api as sm
import missingno as msno
from statsmodels.graphics.tsaplots import plot_acf
from statsmodels.tsa.stattools import adfuller
from statsmodels.stats.diagnostic import het_arch


def load_data(path, index_col, parse_dates):
    data = pd.read_csv(path, index_col=index_col, parse_dates=parse_dates)
    logging.info("data loaded successfully")
    return data

def rolling_average_trend(data, start, finish, col, h_line,
              span_start, span_finish):
    plt.style.use('fivethirtyeight')
    #to see the overall trend more clearly it averages 52 days together
    ax = data.loc[start:finish, col].rolling(window=52).mean().plot(rot=90)
    #ax.axvline(x='2023-01-01',color='red',linestyle='--')
    ax.set_title("52 rolling average window", fontsize=14)
    ax.set_xlabel("Duration", fontsize=12)
    ax.axhline(h_line, color="green", linestyle='--')
    ax.axvspan(span_start, span_finish, color='red', alpha=0.3)
    plt.savefig(f"figures/rolling_average_{col}.png")
    logging.info("52 rolling average window loaded successfully")
    return plt.show()


def time_series_conditions(data, col):
    decomposition = sm.tsa.seasonal_decompose(data[col], period=7)
    fig = decomposition.plot()
    fig.set_size_inches(11, 9)
    plt.savefig(f"figures/time_series_conditions_{col}.png")
    logging.info("decomposition loaded successfully")
    return plt.show()



def sub_plots_visual(data, start, finish, rot):
    data.loc[start:finish].plot(
        subplots=True,
        layout=(5, 3),
        figsize=(18, 14),
        sharex=False,
        rot= rot,
        fontsize=9,
    )
    plt.tight_layout()
    plt.savefig("figures/sub_plots.png")
    logging.info("sub plots loaded successfully")
    return plt.show()


def correlation_matrix(data):
    mask = np.triu(np.ones_like(data.corr()))
    correlation_matrix = sns.heatmap(data.corr(), center=0,
    mask=mask,
    linewidths=1,
    annot=True,
    fmt=".2f",
    annot_kws={"fontsize": 8}
    )
    plt.savefig("figures/correlation_matrix.png")
    logging.info("correlation matrix loaded successfully")
    return plt.show()

def missing_vals(data):
    missing_months = msno.matrix(data.loc['2016-01-01':'2017-12-31'].sort_index(), freq="M")
    missing_months.figure.savefig("figures/missing_months.png")
    logging.info("missing values loaded successfully")
    return missing_months

def autocorrelation(data, col, lags):
    autocorrelation_all = data.apply(
        lambda x: x.autocorr(lag=lags)
    )
    logging.info("autocorrelation loaded successfully")
    acf = plot_acf(np.log(data[col]).diff().dropna(), lags=lags)
    logging.info("acf loaded successfully")
    plt.show()
    return autocorrelation_all, acf

def visual_transformation(data, col):

    original = data[col]
    change = data[col].pct_change(fill_method=None)
    difference = data[col].diff()
    log_difference = np.log(data[col]).diff()

    original.plot(title="Original Prices")
    plt.savefig(f"figures/{original}.png")
    plt.show()

    change.plot(title="Simple Returns")
    plt.savefig(f"figures/{change}.png")
    plt.show()

    difference.plot(title="First-Order Differencing")
    plt.savefig(f"figures/{difference}.png")
    plt.show()

    log_difference.plot(title="Log Returns")
    plt.savefig(f"figures/{log_difference}.png")
    plt.show()
    logging.info("visual transformations loaded successfully")
    return original, change, difference, log_difference

def het_arch_analysis(data, col):
#the magnitude of previous unexpected price movements influences current volatility,
#  regardless of whether those movements were positive or negative.
    result = het_arch(np.log(data[col]).diff().dropna())[1]
    if  result < 0.05:
        print("Reject H0: Significant ARCH effects exist.")
    else:
        print("Fail to reject H0: Insufficient evidence of ARCH effects.")
    return result

def adfuller_analysis(data, col):
    result = adfuller(np.log(data[col]).diff().dropna())[1]
    if result < 0.05:
        print("Reject H0: Evidence of stationarity.")
    else:
        print("Fail to reject H0: Insufficient evidence of stationarity.")
    return result

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)

clean_data = load_data("data/clean_data.csv", index_col='date', parse_dates=True)

missing_data = load_data("data/complete_data_with_missing_vals.csv", index_col='date', parse_dates=True)

rolling_average_trend(clean_data, '2022-01-01','2024-01-01','yahoo_volume',25_000_000_000,'2022-10-01','2022-12-01')

time_series_conditions(clean_data,"bitcoin_open")

sub_plots_visual(clean_data, '2019-01-01','2024-01-01',0)

correlation_matrix(clean_data)

missing_vals(missing_data)

autocorrelation_all, acf = autocorrelation(clean_data, "binance_close", 60)
original, change, difference, log_difference = visual_transformation(clean_data, "binance_close")
het_arch_analysis_result = het_arch_analysis(clean_data, "binance_close")
adfuller_analysis_result = adfuller_analysis(clean_data,"binance_close")
