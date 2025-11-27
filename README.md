# BOTIBOT – Bot de señales técnicas para Telegram

Este repositorio contiene un bot completo y modular que genera **señales técnicas educativas** usando:

- **Parabolic SAR**
- **Estocástico (%K y %D)**
- **Niveles de Fibonacci** para *target price* y *stop loss*
- **Datos de Yahoo Finance**

El bot se conecta a **Telegram** a través de un bot creado con **BotFather**, permite elegir un ticker, genera el gráfico y envía un análisis técnico completo.

> ⚠️ Este proyecto es **exclusivamente educativo**. No constituye asesoría financiera ni recomendaciones de inversión.

---

## 📂 Estructura del proyecto

```
botibot/
├─ bot.py
├─ config.py
├─ data_loader.py
├─ indicators.py
├─ signals.py
├─ plotting.py
├─ requirements.txt
└─ .gitignore
```

### Descripción de archivos

| Archivo | Función |
|--------|---------|
| `bot.py` | Lógica del bot de Telegram (comandos, botones, respuestas). |
| `config.py` | Configuración general: token, tickers, fechas. |
| `data_loader.py` | Descarga datos OHLC desde Yahoo Finance. |
| `indicators.py` | Cálculo de SAR, Estocástico y niveles de Fibonacci. |
| `signals.py` | Generación del análisis técnico textual. |
| `plotting.py` | Gráfico de velas + SAR + líneas de Fibonacci. |
| `requirements.txt` | Dependencias necesarias. |
| `.gitignore` | Exclusiones del repositorio. |

---

## 🧩 Indicadores utilizados

### ✔ Parabolic SAR
Se usa para identificar dirección de tendencia y posibles puntos de reversión.

### ✔ Estocástico (%K y %D)
- Sobrecompra: >80  
- Sobreventa: <20  
Se usa para validar señales cuando coincide con el SAR.

### ✔ Niveles de Fibonacci
Calculados desde el máximo/mínimo de los últimos `n` días (por defecto 60):

- 0%
- 23.6%
- 38.2%
- 50%
- 61.8%
- 78.6%
- 100%

Se utilizan para definir niveles educativos de **tp/sl**.

---

## 📦 Instalación

### 1. Clonar el proyecto

```bash
git clone https://github.com/AnaJZP/botibot.git
cd botibot
```

### 2. Crear entorno virtual (opcional pero recomendado)

```bash
python -m venv venv
venv\Scriptsctivate   # Windows
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

> Este proyecto fuerza `urllib3<2` para evitar el error  
> `ModuleNotFoundError: urllib3.contrib.appengine`.

---

## 🤖 Configuración del bot de Telegram

1. Abre **Telegram**
2. Escribe a **@BotFather**
3. Crea un bot:

```
/newbot
```

4. Copia el token generado (formato):

```
123456789:ABCdefGhijKLMNopQRstUvWxYZ
```

5. Pégalo en `config.py`:

```python
TELEGRAM_TOKEN = "AQUI_TU_TOKEN"
```

---

## ▶ Ejecutar el bot

```bash
python bot.py
```

Si todo carga correctamente, verás:

```
Start polling
```

Tu bot ya estará activo.

---

## 💬 Uso dentro de Telegram

1. Entra a tu bot
2. Escribe:

```
/start
```

El bot mostrará una lista de tickers.

Al seleccionar uno, enviará:

- 📈 Gráfico de velas + SAR + Fibonacci  
- 🧠 Resumen técnico  
- 🎯 Target / Stop sugeridos

También puedes usar:

```
/ticker AAPL
```

---

## 🛠 Solución al error `urllib3.contrib.appengine`

Si aparece:

```
ModuleNotFoundError: No module named 'urllib3.contrib.appengine'
```

solución inmediata:

```bash
pip install "urllib3<2"
```

o reinstalar requisitos:

```bash
pip install -r requirements.txt
```

---

## 🧩 Extensiones posibles

- Añadir **RSI**, **Bollinger**, **MACD**
- Registrar señales en CSV
- Generar dashboard
- Conectar con API de trading (paper trading)

---

## 🧡 Créditos

Desarrollado por **Ana Lorena Jiménez Preciado** .  
Pensado para fines educativos, análisis y experimentación con bots de Telegram.

---

## 📜 Licencia

SEPI ESE IPN – uso libre para fines educativos.

