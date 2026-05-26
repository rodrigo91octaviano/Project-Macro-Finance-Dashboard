"""
services/forex_service.py
--------------------------
Cotação USD/BRL em tempo real.

Primária:   yfinance  (ticker "BRL=X" ou "USDBRL=X") — sem chave
Fallback:   AwesomeAPI (https://economia.awesomeapi.com.br) — sem chave

Histórico de variações: history_service.get_historical_changes("BRL=X")
"""

import requests
import streamlit as st
import yfinance as yf

from .history_service import get_historical_changes

# Tickers que o yfinance aceita para USD/BRL
YF_TICKERS = ["BRL=X", "USDBRL=X", "BRL=X"]

# Fallback: AwesomeAPI
AWESOME_URL = "https://economia.awesomeapi.com.br/json/last/USD-BRL"


@st.cache_data(ttl=300)  # Cache de 5 minutos
def get_usd_brl() -> dict | None:
    """
    Retorna cotação atual do USD/BRL com variação 24h e histórico.

    Returns:
        {
          price      (float): cotação atual
          change_1d  (float): variação % nas últimas 24h
          history    (dict):  variações para 1d/7d/30d/90d/6m/1y
          source     (str):   qual API retornou o dado
        }
    """
    # ── Tentativa 1: yfinance ──────────────────────────────────────────────
    for ticker in YF_TICKERS:
        try:
            data = yf.Ticker(ticker)
            info = data.fast_info

            price = float(info.last_price or 0)
            if price > 0:
                history = get_historical_changes(ticker)
                return {
                    "price":     price,
                    "change_1d": history.get("1d"),
                    "history":   history,
                    "source":    "yfinance",
                }
        except Exception:
            continue  # Tenta próximo ticker

    # ── Tentativa 2: AwesomeAPI (fallback) ────────────────────────────────
    try:
        resp = requests.get(AWESOME_URL, timeout=10)
        resp.raise_for_status()
        quote = resp.json()["USDBRL"]

        price = float(quote["bid"])
        change_1d = float(quote.get("pctChange", 0))

        # Histórico via yfinance mesmo que o preço veio do fallback
        history = get_historical_changes("BRL=X")
        history["1d"] = change_1d  # sobrescreve o 1d com o valor em tempo real

        return {
            "price":     price,
            "change_1d": change_1d,
            "history":   history,
            "source":    "awesomeapi",
        }
    except Exception:
        pass

    return None  # Ambas as fontes falharam
