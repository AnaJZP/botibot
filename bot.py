# bot.py

import os
import warnings

# Silenciar warnings molestos pero no críticos
warnings.filterwarnings(
    "ignore",
    message="python-telegram-bot is using upstream urllib3",
    category=UserWarning
)
warnings.filterwarnings(
    "ignore",
    message="pkg_resources is deprecated as an API",
    category=UserWarning
)
warnings.filterwarnings(
    "ignore",
    message="YF.download() has changed argument auto_adjust default to True",
    category=UserWarning
)

from telegram import InlineKeyboardMarkup, InlineKeyboardButton, Update
from telegram.ext import (
    Updater,
    CommandHandler,
    CallbackQueryHandler,
    CallbackContext,
)

from config import TELEGRAM_TOKEN, TICKERS
from data_loader import get_ohlc_data
from indicators import add_indicators
from signals import generate_signal_summary
from plotting import create_chart


def start(update: Update, context: CallbackContext) -> None:
    """
    /start – muestra un teclado con los tickers disponibles.
    """
    keyboard = [
        [InlineKeyboardButton(t, callback_data=t)] for t in TICKERS
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    update.message.reply_text(
        "Hola 👋 Soy *BOTIBOT*, un bot educativo de señales técnicas.\n\n"
        "Selecciona un ticker para ver el gráfico y un resumen de la señal:",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )


def help_command(update: Update, context: CallbackContext) -> None:
    """
    /help – ayuda básica.
    """
    update.message.reply_text(
        "Usa /start para elegir un ticker desde botones.\n"
        "También puedes usar /ticker AAPL para analizar un ticker específico.\n\n"
        "El bot descarga datos de Yahoo Finance, calcula SAR, Estocástico y "
        "niveles de Fibonacci, y envía un gráfico con un comentario educativo."
    )


def ticker_command(update: Update, context: CallbackContext) -> None:
    """
    /ticker AAPL – permite escribir manualmente el ticker.
    """
    if len(context.args) == 0:
        update.message.reply_text("Uso: /ticker AAPL")
        return

    ticker = context.args[0].upper()
    update.message.reply_text(f"Procesando {ticker} ...")
    send_analysis(update.effective_chat.id, context, ticker)


def button(update: Update, context: CallbackContext) -> None:
    """
    Maneja la selección del ticker desde los botones.
    """
    query = update.callback_query
    ticker = query.data

    query.answer()
    query.edit_message_text(text=f"Generando señales para {ticker} ...")

    send_analysis(query.message.chat_id, context, ticker)


def send_analysis(chat_id, context: CallbackContext, ticker: str) -> None:
    """
    Descarga datos, calcula indicadores, genera gráfico y envía todo al chat.
    Versión con etapas para depurar dónde ocurre el error de Series.
    """
    import traceback

    try:
        # 1) Descarga de datos
        try:
            df = get_ohlc_data(ticker)
        except Exception as e:
            context.bot.send_message(
                chat_id=chat_id,
                text=f"⚠️ Error en etapa=datos para {ticker}: {e}"
            )
            print("TRACEBACK DATOS".center(60, "-"))
            traceback.print_exc()
            return

        # 2) Indicadores
        try:
            df_ind, fib_levels = add_indicators(df)
        except Exception as e:
            context.bot.send_message(
                chat_id=chat_id,
                text=f"⚠️ Error en etapa=indicadores para {ticker}: {e}"
            )
            print("TRACEBACK INDICADORES".center(60, "-"))
            traceback.print_exc()
            return

        # 3) Texto de señales
        try:
            summary_text = generate_signal_summary(df_ind, fib_levels, ticker)
        except Exception as e:
            context.bot.send_message(
                chat_id=chat_id,
                text=f"⚠️ Error en etapa=señales para {ticker}: {e}"
            )
            print("TRACEBACK SEÑALES".center(60, "-"))
            traceback.print_exc()
            return

        # 4) Gráfico
        try:
            filename = f"{ticker}_chart.png"
            create_chart(df_ind, fib_levels, ticker, filename)
        except Exception as e:
            context.bot.send_message(
                chat_id=chat_id,
                text=f"⚠️ Error en etapa=gráfico para {ticker}: {e}"
            )
            print("TRACEBACK GRAFICO".center(60, "-"))
            traceback.print_exc()
            return

        # 5) Si todo salió bien, enviamos imagen y texto
        with open(filename, "rb") as img:
            context.bot.send_photo(chat_id=chat_id, photo=img)

        context.bot.send_message(
            chat_id=chat_id,
            text=summary_text,
            parse_mode="Markdown"
        )

        try:
            os.remove(filename)
        except OSError:
            pass

    except Exception as e:
        # Catch ultra-genérico por si algo raro se escapa
        context.bot.send_message(
            chat_id=chat_id,
            text=f"⚠️ Ocurrió un error inesperado al procesar {ticker}: {e}"
        )
        print("TRACEBACK GENERAL".center(60, "-"))
        traceback.print_exc()



def main():
    """
    Punto de entrada del bot.
    """
    updater = Updater(TELEGRAM_TOKEN, use_context=True)
    dp = updater.dispatcher

    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(CommandHandler("help", help_command))
    dp.add_handler(CommandHandler("ticker", ticker_command))
    dp.add_handler(CallbackQueryHandler(button))

    updater.start_polling()
    updater.idle()


if __name__ == "__main__":
    main()
