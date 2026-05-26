"""
services/crypto_service.py
---------------------------
Preços de criptomoedas em tempo real.

Primária:  CoinGecko API v3 (sem chave, rate-limited)
Fallback:  yfinance (tickers como "BTC-USD")

Histórico: history_service.get_historical_changes("<ticker>-USD")
"""

import requests
import streamlit as st
import yfinance as yf

from .history_service import get_historical_changes

COINGECKO_URL = "https://api.coingecko.com/api/v3/coins/markets"

# Configuração central de cada cripto:
# coingecko_id → {symbol, name, yf_ticker}
CRYPTOS = {
    "bitcoin":   {"symbol": "BTC",  "name": "Bitcoin",  "yf": "BTC-USD"},
    "ethereum":  {"symbol": "ETH",  "name": "Ethereum", "yf": "ETH-USD"},
    "solana":    {"symbol": "SOL",  "name": "Solana",   "yf": "SOL-USD"},
    "ripple":    {"symbol": "XRP",  "name": "XRP",      "yf": "XRP-USD"},
    "usd-coin":  {"symbol": "USDC", "name": "USDC",     "yf": "USDC-USD"},
}


@st.cache_data(ttl=60)  # Cache de 1 minuto — criptos mudam rápido
def get_crypto_prices() -> dict:
    """
    Retorna preços e histórico de todas as criptos configuradas.

    Returns:
        dict keyed por coingecko_id:
        {
          symbol     (str)
          name       (str)
          price      (float)
          change_1d  (float | None)
          market_cap (float)
          volume_24h (float)
          history    (dict): 1d/7d/30d/90d/6m/1y
          source     (str)
        }
    """
    result = {}

    # ── Tentativa 1: CoinGecko (todos de uma vez) ──────────────────────────
    cg_data = _fetch_coingecko()

    for coin_id, meta in CRYPTOS.items():
        if coin_id in cg_data:
            coin  = cg_data[coin_id]
            history = get_historical_changes(meta["yf"])
            # 1d do CoinGecko é mais preciso (tempo real)
            history["1d"] = coin.get("change_1d")

            result[coin_id] = {**meta, **coin, "history": history, "source": "coingecko"}
        else:
            # ── Fallback individual: yfinance ──────────────────────────────
            yf_data = _fetch_yfinance(meta["yf"])
            if yf_data:
                history = get_historical_changes(meta["yf"])
                result[coin_id] = {
                    **meta,
                    **yf_data,
                    "history": history,
                    "source": "yfinance",
                }

    return result


def _fetch_coingecko() -> dict:
    """Busca todos os coins no CoinGecko em uma única chamada."""
    try:
        params = {
            "vs_currency": "usd",
            "ids": ",".join(CRYPTOS.keys()),
            "order": "market_cap_desc",
            "per_page": len(CRYPTOS),
            "page": 1,
            "sparkline": False,
        }
        resp = requests.get(COINGECKO_URL, params=params, timeout=10)
        resp.raise_for_status()

        out = {}
        for coin in resp.json():
            out[coin["id"]] = {
                "price":      float(coin.get("current_price") or 0),
                "change_1d":  float(coin.get("price_change_percentage_24h") or 0),
                "market_cap": float(coin.get("market_cap") or 0),
                "volume_24h": float(coin.get("total_volume") or 0),
            }
        return out
    except Exception:
        return {}


def _fetch_yfinance(yf_ticker: str) -> dict | None:
    """Busca preço atual de um ticker via yfinance."""
    try:
        ticker = yf.Ticker(yf_ticker)
        price  = float(ticker.fast_info.last_price or 0)
        if price > 0:
            return {
                "price":      price,
                "change_1d":  None,
                "market_cap": 0,
                "volume_24h": 0,
            }
    except Exception:
        pass
    return None
