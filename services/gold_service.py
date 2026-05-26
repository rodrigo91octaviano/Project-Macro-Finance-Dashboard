"""
services/gold_service.py
-------------------------
Preço do ouro (XAU) em USD e BRL.

Primária:  yfinance  (ticker "GC=F" = Gold Futures) — sem chave
Fallback:  gold-api.com — sem chave, endpoint público

Histórico: history_service.get_historical_changes("GC=F")
"""

import requests
import streamlit as st
import yfinance as yf

from .history_service import get_historical_changes

YF_TICKER    = "GC=F"            # Gold Futures (COMEX) no yfinance
GOLD_API_URL = "https://api.gold-api.com/price/XAU"


@st.cache_data(ttl=600)  # Cache de 10 minutos
def get_gold_usd() -> dict | None:
    """
    Retorna preço atual do ouro em USD por onça troy com histórico.

    Returns:
        {
          price      (float): preço atual em USD/oz
          change_1d  (float | None): variação % 24h
          history    (dict): variações 1d/7d/30d/90d/6m/1y
          source     (str)
        }
    """
    # ── Tentativa 1: yfinance (Gold Futures) ──────────────────────────────
    try:
        ticker = yf.Ticker(YF_TICKER)
        price  = float(ticker.fast_info.last_price or 0)

        if price > 0:
            history = get_historical_changes(YF_TICKER)
            return {
                "price":     price,
                "change_1d": history.get("1d"),
                "history":   history,
                "source":    "yfinance",
            }
    except Exception:
        pass

    # ── Tentativa 2: gold-api.com (fallback) ──────────────────────────────
    try:
        resp = requests.get(GOLD_API_URL, timeout=10)
        resp.raise_for_status()
        data  = resp.json()
        price = float(data.get("price", 0))

        if price > 0:
            history = get_historical_changes(YF_TICKER)
            return {
                "price":     price,
                "change_1d": history.get("1d"),
                "history":   history,
                "source":    "gold-api",
            }
    except Exception:
        pass

    return None


def get_gold_brl(gold_usd: float, usd_brl: float) -> float:
    """Converte ouro USD/oz → BRL/oz."""
    return gold_usd * usd_brl
