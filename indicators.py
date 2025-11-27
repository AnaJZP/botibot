# indicators.py

import pandas as pd
import numpy as np


def parabolic_sar(high, low, step: float = 0.02, max_step: float = 0.2) -> pd.Series:
    """Cálculo manual del Parabolic SAR."""
    # 1) Aplanamos los datos para evitar el error "must be 1-dimensional"
    high_arr = np.asarray(high).reshape(-1)
    low_arr = np.asarray(low).reshape(-1)

    # Trabajamos con Series sin indice temporal internamente para el loop
    high_s = pd.Series(high_arr)
    low_s = pd.Series(low_arr)

    n = len(high_s)
    psar = pd.Series(np.zeros(n), dtype="float64")
    
    bull = True
    af = step
    ep = high_s.iloc[0]
    psar.iloc[0] = low_s.iloc[0]

    for i in range(1, n):
        prior_psar = psar.iloc[i - 1]

        if bull:
            psar_i = prior_psar + af * (ep - prior_psar)
            if i >= 2:
                psar_i = min(psar_i, low_s.iloc[i - 1], low_s.iloc[i - 2])
            else:
                psar_i = min(psar_i, low_s.iloc[i - 1])

            if high_s.iloc[i] > ep:
                ep = high_s.iloc[i]
                af = min(af + step, max_step)

            if low_s.iloc[i] < psar_i:
                bull = False
                psar_i = ep
                ep = low_s.iloc[i]
                af = step
        else:
            psar_i = prior_psar + af * (ep - prior_psar)
            if i >= 2:
                psar_i = max(psar_i, high_s.iloc[i - 1], high_s.iloc[i - 2])
            else:
                psar_i = max(psar_i, high_s.iloc[i - 1])

            if low_s.iloc[i] < ep:
                ep = low_s.iloc[i]
                af = min(af + step, max_step)

            if high_s.iloc[i] > psar_i:
                bull = True
                psar_i = ep
                ep = high_s.iloc[i]
                af = step

        psar.iloc[i] = psar_i

    return psar


def stochastic_oscillator(high, low, close, window: int = 14, smooth_window: int = 3):
    """Oscilador Estocástico clásico (%K y %D)."""
    # 1) Aplanamos los datos. Esto arregla el error "got ndarray of shape (252, 1)"
    high_s = pd.Series(np.asarray(high).reshape(-1))
    low_s = pd.Series(np.asarray(low).reshape(-1))
    close_s = pd.Series(np.asarray(close).reshape(-1))

    # 2) Cálculos matemáticos (el índice aquí es 0, 1, 2...)
    lowest_low = low_s.rolling(window).min()
    highest_high = high_s.rolling(window).max()

    # Evitamos división por cero reemplazando 0 por NaN temporalmente
    denom = highest_high - lowest_low
    denom = denom.replace(0, np.nan)

    k = 100 * ((close_s - lowest_low) / denom)
    d = k.rolling(smooth_window).mean()

    return k, d


def add_indicators(df: pd.DataFrame, fib_window: int = 60):
    """Añade SAR y Estocástico, gestionando cuidadosamente los índices de fecha."""
    df = df.copy()

    # --- 1) Parabolic SAR ---
    # Calculamos (devuelve serie con índice 0,1,2...)
    psar_values = parabolic_sar(df["High"], df["Low"])
    # Asignamos el índice de fechas original del DF
    psar_values.index = df.index 
    df["SAR"] = psar_values

    # --- 2) Estocástico ---
    # Calculamos (devuelve series con índice 0,1,2...)
    k_vals, d_vals = stochastic_oscillator(df["High"], df["Low"], df["Close"])
    
    # IMPORTANTE: Reasignar el índice de fechas antes de meterlo al DF
    k_vals.index = df.index
    d_vals.index = df.index
    
    df["%K"] = k_vals
    df["%D"] = d_vals

    # --- 3) Niveles de Fibonacci ---
    recent = df.tail(fib_window)
    
    # Usamos np.nanmin/max con values.flatten() para seguridad total
    low_val = float(np.nanmin(recent["Low"].values.flatten()))
    high_val = float(np.nanmax(recent["High"].values.flatten()))

    diff = high_val - low_val
    if diff == 0:
        diff = 1.0 

    fib_levels = {
        "0.0%": high_val,
        "23.6%": high_val - 0.236 * diff,
        "38.2%": high_val - 0.382 * diff,
        "50.0%": (high_val + low_val) / 2.0,
        "61.8%": high_val - 0.618 * diff,
        "78.6%": high_val - 0.786 * diff,
        "100.0%": low_val,
    }

    return df, fib_levels