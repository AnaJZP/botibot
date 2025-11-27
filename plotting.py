# plotting.py

import matplotlib
# --- CORRECCIÓN CRÍTICA ---
# Forzamos el backend 'Agg' (no interactivo) para evitar errores
# de "main thread" cuando se ejecuta desde el bot de Telegram.
matplotlib.use('Agg')
# --------------------------

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from mplfinance.original_flavor import candlestick_ohlc


def create_chart(
    df: pd.DataFrame,
    fib_levels: dict,
    ticker: str,
    filename: str = "chart.png",
):
    """
    Genera un gráfico de velas con Matplotlib:
    - Usa columnas OHLC de df (Open, High, Low, Close)
    - Dibuja el SAR si existe
    - Añade niveles de Fibonacci como líneas horizontales
    - Guarda el resultado en filename
    """

    # --- 1) Validar y preparar OHLC ---
    expected_ohlc = ["Open", "High", "Low", "Close"]
    for col in expected_ohlc:
        if col not in df.columns:
            raise ValueError(
                f"Falta la columna '{col}' en los datos para {ticker}. "
                f"Columnas presentes: {list(df.columns)}"
            )

    # Copia solo OHLC
    df_ohlc = df[expected_ohlc].copy()

    # Asegurar tipo float
    df_ohlc = df_ohlc.astype("float64")

    # Quitar filas con NaN
    df_ohlc.dropna(inplace=True)

    if df_ohlc.empty:
        raise ValueError(
            f"No hay datos OHLC válidos para graficar {ticker} después de limpiar."
        )

    # --- 2) Convertir fechas a formato numérico para candlestick_ohlc ---
    # Usamos el índice como fecha
    if not isinstance(df_ohlc.index, pd.DatetimeIndex):
        raise ValueError("El índice del DataFrame debe ser DatetimeIndex para graficar.")

    df_plot = df_ohlc.copy()
    df_plot["Date"] = mdates.date2num(df_plot.index.to_pydatetime())

    # Reordenamos columnas al formato [Date, Open, High, Low, Close]
    df_ohlc_array = df_plot[["Date", "Open", "High", "Low", "Close"]].values

    # --- 3) Crear figura y eje ---
    fig, ax = plt.subplots(figsize=(10, 6))

    # Velas
    candlestick_ohlc(
        ax,
        df_ohlc_array,
        width=0.6,  # ancho de la vela
        colorup="g",
        colordown="r",
        alpha=0.8,
    )

    # Formato de fechas en el eje X
    ax.xaxis_date()
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y-%m-%d"))
    fig.autofmt_xdate(rotation=45)

    ax.set_title(f"{ticker} - SAR + Niveles de Fibonacci")
    ax.set_ylabel("Precio")

    # --- 4) Dibujar SAR si existe ---
    if "SAR" in df.columns:
        sar_series = df["SAR"].reindex(df_ohlc.index).astype("float64")

        ax.scatter(
            df_ohlc.index,
            sar_series,
            s=20,
            marker=".",
            color="k",
            label="SAR",
            zorder=3,
        )

    # --- 5) Dibujar líneas de Fibonacci ---
    for name, lvl in fib_levels.items():
        try:
            lvl_float = float(lvl)
        except (TypeError, ValueError):
            continue

        ax.axhline(
            y=lvl_float,
            linestyle="--",
            linewidth=0.7,
            color="gray",
            alpha=0.7,
        )
        # Etiqueta discreta al lado derecho
        ax.text(
            1.002,
            lvl_float,
            name,
            transform=ax.get_yaxis_transform(),
            fontsize=8,
            va="center",
        )

    ax.legend(loc="best")

    # --- 6) Guardar y cerrar ---
    plt.tight_layout()
    fig.savefig(filename, dpi=150)
    plt.close(fig)