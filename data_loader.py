# data_loader.py

import yfinance as yf
import pandas as pd
from config import START_DATE, LOOKBACK_DAYS


def get_ohlc_data(ticker: str) -> pd.DataFrame:
    """
    Descarga datos OHLC del ticker desde Yahoo Finance,
    quita zona horaria y se queda con los últimos LOOKBACK_DAYS.
    """

    df = yf.download(
        ticker,
        start=START_DATE,
        auto_adjust=False,   # fijamos explícitamente para evitar warning
        progress=False       # sin barra de progreso
    )

    if df.empty:
        raise ValueError(f"No se pudieron descargar datos para {ticker}")

    # Nos quedamos con las columnas OHLC
    df = df[['Open', 'High', 'Low', 'Close']].dropna()

    # Quitamos zona horaria del índice si viene con tz
    if df.index.tz is not None:
        df.index = df.index.tz_localize(None)

    # Últimos LOOKBACK_DAYS
    df = df.tail(LOOKBACK_DAYS)

    return df
