"""
services/oil_service.py
-----------------------
Preço do petróleo WTI (West Texas Intermediate) em USD por barril.

Primária:  yfinance (ticker "CL=F" = WTI Crude Oil Futures) — sem chave
Histórico: history_service.get_historical_changes("CL=F")
"""

import streamlit as st
import yfinance as yf

from .history_service import get_historical_changes

WTI_TICKER = "CL=F"


@st.cache_data(ttl=600)  # Cache de 10 minutos
def get_oil_usd() -> dict | None:
    """
    Retorna preço atual do petróleo WTI em USD por barril com histórico.

    Returns:
        {
          price      (float): preço atual em USD/barril
          change_1d  (float | None): variação % 24h
          history    (dict): variações 1d/7d/30d/90d/6m/1y
          source     (str)
        }
    """
    # Tentativa 1: fast_info
    try:
        ticker = yf.Ticker(WTI_TICKER)
        price  = float(ticker.fast_info.last_price or 0)
        if price > 0:
            history = get_historical_changes(WTI_TICKER)
            return {
                "price":     price,
                "change_1d": history.get("1d"),
                "history":   history,
                "source":    "yfinance",
            }
    except Exception:
        pass

    # Tentativa 2: download recente (fallback)
    try:
        df = yf.download(WTI_TICKER, period="2d", progress=False, auto_adjust=True)
        if not df.empty:
            price = float(df["Close"].iloc[-1])
            if price > 0:
                history = get_historical_changes(WTI_TICKER)
                return {
                    "price":     price,
                    "change_1d": history.get("1d"),
                    "history":   history,
                    "source":    "yfinance",
                }
    except Exception:
        pass

    return None
