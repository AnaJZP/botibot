# signals.py

import pandas as pd
import numpy as np

def generate_signal_summary(df: pd.DataFrame, fib_levels: dict, ticker: str) -> str:
    """
    Genera un texto con resumen técnico.
    
    CORRECCIONES APLICADAS:
    1. Fix FutureWarning: Extracción explícita de escalares para evitar el error de conversión.
    2. Resiliencia: Busca el último dato válido (no N/A).
    3. Lógica: Agrega nivel de confianza en la señal.
    """

    if df.empty:
        return f"⚠️ No hay datos para analizar {ticker}."

    # --- 1) Función auxiliar para extraer el último valor REAL ---
    def get_last_valid(series):
        # Eliminamos vacíos
        valid = series.dropna()
        if valid.empty:
            return np.nan
        
        # Tomamos el último valor
        val = valid.iloc[-1]
        
        # Si por alguna razón sigue siendo una Serie de 1 elemento, sacamos el escalar
        if isinstance(val, pd.Series):
            val = val.iloc[0]
            
        return float(val)

    # --- 2) Extracción de valores ---
    close = get_last_valid(df["Close"])
    sar   = get_last_valid(df["SAR"])
    k     = get_last_valid(df["%K"])
    d     = get_last_valid(df["%D"])

    # Validación crítica: sin precio no hay análisis
    if np.isnan(close):
        return f"⚠️ Error: No hay precio de cierre disponible para {ticker}."

    # --- 3) Análisis de SAR ---
    # Si no hay SAR, asumimos neutro para no romper, pero avisamos
    if np.isnan(sar):
        sar_side = "neutro"
        sar_state = "N/A"
    else:
        if close > sar:
            sar_side = "alcista"
            sar_icon = "🟢"
        else:
            sar_side = "bajista"
            sar_icon = "🔴"
        sar_state = f"{sar:.2f} {sar_icon}"

    # --- 4) Análisis de Estocástico ---
    if np.isnan(k) or np.isnan(d):
        stoch_state = "Calculando..."
        # Valores neutros 'dummy' para que la lógica de abajo no falle
        k, d = 50.0, 50.0
    else:
        stoch_state = f"%K={k:.1f} | %D={d:.1f}"

    # --- 5) Lógica de Señal y Confianza ---
    overbought = 80.0
    oversold = 20.0
    
    signal = "ESPERA / NEUTRAL"
    confidence = "N/A"
    
    # --- Escenario ALCISTA (SAR debajo del precio) ---
    if sar_side == "alcista":
        # Caso ideal: SAR dice sube Y Estocástico está barato (sobreventa)
        if (k < oversold) and (d < oversold):
            signal = "COMPRA (Rebote)"
            confidence = "ALTA ⭐⭐⭐"
        # Caso peligroso: SAR dice sube PERO Estocástico ya está carísimo
        elif (k > overbought):
            signal = "PRECAUCIÓN (Sobrecompra)"
            confidence = "BAJA ⚠️"
        else:
            signal = "TENDENCIA ALCISTA"
            confidence = "MEDIA ⭐⭐"

    # --- Escenario BAJISTA (SAR encima del precio) ---
    elif sar_side == "bajista":
        # Caso ideal: SAR dice baja Y Estocástico está caro (sobrecompra)
        if (k > overbought) and (d > overbought):
            signal = "VENTA (Giro)"
            confidence = "ALTA ⭐⭐⭐"
        # Caso peligroso: SAR dice baja PERO Estocástico ya está muy barato
        elif (k < oversold):
            signal = "PRECAUCIÓN (Sobreventa)"
            confidence = "BAJA ⚠️"
        else:
            signal = "TENDENCIA BAJISTA"
            confidence = "MEDIA ⭐⭐"
            
    else:
        confidence = "NULA"

    # --- 6) Niveles de Fibonacci (TP / SL sugeridos) ---
    try:
        # Limpiamos niveles que no sean números
        fib_clean = {k: float(v) for k, v in fib_levels.items() if not np.isnan(float(v))}
        
        above = [(n, v) for n, v in fib_clean.items() if v > close]
        below = [(n, v) for n, v in fib_clean.items() if v < close]

        if sar_side == "alcista":
            target = min(above, key=lambda x: x[1]) if above else ("Max", close*1.05)
            stop   = max(below, key=lambda x: x[1]) if below else ("Min", close*0.95)
            trend_dir = "ALCISTA"
        elif sar_side == "bajista":
            target = max(below, key=lambda x: x[1]) if below else ("Min", close*0.95)
            stop   = min(above, key=lambda x: x[1]) if above else ("Max", close*1.05)
            trend_dir = "BAJISTA"
        else:
            target = ("-", 0)
            stop = ("-", 0)
            trend_dir = "REFERENCIA"
            
        tp_val = target[1] if isinstance(target, tuple) else target
        sl_val = stop[1] if isinstance(stop, tuple) else stop
        
        fib_text = (
            f"📌 *Niveles ({trend_dir}):*\n"
            f"• TP (Obj): {target[0]} ({tp_val:.2f})\n"
            f"• SL (Stop): {stop[0]} ({sl_val:.2f})"
        )
    except Exception:
        fib_text = "📌 *Niveles:* No calculados."

    # --- 7) Texto Final ---
    text = f"""
📊 *Análisis Técnico: {ticker}*
💵 *Precio:* {close:.2f} USD

🛠 *Indicadores:*
• SAR: {sar_state}
• Estocástico: {stoch_state}

🎯 *Señal:* {signal}
⚖️ *Confianza:* {confidence}

{fib_text}
"""
    return text