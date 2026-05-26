"""
services/indices_service.py
----------------------------
Índices de mercado globais via yfinance (única fonte, cobertura total).

Brasil:    ^BVSP (Ibovespa), IFIX.SA (Fundos Imobiliários)
EUA:       ^GSPC (S&P 500), ^IXIC (Nasdaq), ^DJI (Dow Jones)
Argentina: ^MERV (Merval)
China:     000001.SS (Shanghai Composite), ^HSI (Hang Seng)
"""

import streamlit as st
import yfinance as yf

from .history_service import get_historical_changes

# Configuração de cada índice: ticker yfinance → metadados de exibição
INDICES = {
    # Brasil
    "^BVSP":     {"name": "Ibovespa",   "country": "🇧🇷 Brasil",    "flag": "🇧🇷", "currency": "BRL"},
    "IFIX.SA":   {"name": "IFIX",        "country": "🇧🇷 Brasil",    "flag": "🇧🇷", "currency": "BRL"},
    # EUA
    "^GSPC":     {"name": "S&P 500",     "country": "🇺🇸 EUA",       "flag": "🇺🇸", "currency": "USD"},
    "^IXIC":     {"name": "Nasdaq",      "country": "🇺🇸 EUA",       "flag": "🇺🇸", "currency": "USD"},
    "^DJI":      {"name": "Dow Jones",   "country": "🇺🇸 EUA",       "flag": "🇺🇸", "currency": "USD"},
    # Argentina
    "^MERV":     {"name": "Merval",      "country": "🇦🇷 Argentina", "flag": "🇦🇷", "currency": "ARS"},
    # China
    "000001.SS": {"name": "Shanghai",    "country": "🇨🇳 China",     "flag": "🇨🇳", "currency": "CNY"},
    "^HSI":      {"name": "Hang Seng",   "country": "🇨🇳 China",     "flag": "🇨🇳", "currency": "HKD"},
}

# Agrupa por país para o layout do dashboard
COUNTRIES = {
    "🇧🇷 Brasil":    ["^BVSP", "IFIX.SA"],
    "🇺🇸 EUA":       ["^GSPC", "^IXIC", "^DJI"],
    "🇦🇷 Argentina": ["^MERV"],
    "🇨🇳 China":     ["000001.SS", "^HSI"],
}


@st.cache_data(ttl=600)  # Cache de 10 minutos para índices
def get_all_indices() -> dict:
    """
    Busca preço atual e histórico de todos os índices configurados.

    Returns:
        dict keyed pelo ticker yfinance:
        {
          name      (str)
          country   (str)
          flag      (str)
          currency  (str)
          price     (float)
          change_1d (float | None)
          history   (dict): 1d/7d/30d/90d/6m/1y
        }
    """
    result = {}

    for ticker, meta in INDICES.items():
        data = _fetch_index(ticker)
        if data:
            history = get_historical_changes(ticker)
            result[ticker] = {
                **meta,
                "price":     data["price"],
                "change_1d": history.get("1d"),
                "history":   history,
            }

    return result


def _fetch_index(ticker: str) -> dict | None:
    """Busca preço atual de um índice via yfinance com fallback de método."""
    # Método 1: fast_info (mais rápido)
    try:
        t     = yf.Ticker(ticker)
        price = float(t.fast_info.last_price or 0)
        if price > 0:
            return {"price": price}
    except Exception:
        pass

    # Método 2: history recente (fallback)
    try:
        df = yf.download(ticker, period="2d", progress=False, auto_adjust=True)
        if not df.empty:
            price = float(df["Close"].iloc[-1])
            if price > 0:
                return {"price": price}
    except Exception:
        pass

    return None
