"""
services/history_service.py
----------------------------
Busca variações percentuais históricas para qualquer ticker do yfinance.
Períodos suportados: 1d, 7d, 30d, 90d, 6m, 1y

Usado por todos os outros serviços como fonte de dados históricos unificada.
yfinance é a fonte primária — sem chave, gratuita, cobertura ampla.
"""

import streamlit as st
import yfinance as yf
import pandas as pd
from datetime import datetime, timedelta


# Períodos que queremos calcular e seus labels de exibição
PERIODS = {
    "1d":  {"days": 2,   "label": "1D"},
    "7d":  {"days": 8,   "label": "7D"},
    "30d": {"days": 31,  "label": "30D"},
    "90d": {"days": 92,  "label": "90D"},
    "6m":  {"days": 183, "label": "6M"},
    "1y":  {"days": 366, "label": "1A"},
}


@st.cache_data(ttl=3600)  # Cache de 1 hora para dados históricos
def get_historical_changes(ticker: str) -> dict:
    """
    Calcula a variação percentual de um ticker para cada período definido.

    Args:
        ticker: símbolo do Yahoo Finance (ex: "BTC-USD", "^BVSP", "EURUSD=X")

    Returns:
        dict com chaves "1d", "7d", "30d", "90d", "6m", "1y"
        cada uma contendo float (%) ou None se não disponível.
    """
    result = {p: None for p in PERIODS}

    try:
        # Baixa 400 dias de histórico para cobrir todos os períodos de uma vez
        end   = datetime.today()
        start = end - timedelta(days=400)

        df = yf.download(
            ticker,
            start=start.strftime("%Y-%m-%d"),
            end=end.strftime("%Y-%m-%d"),
            progress=False,
            auto_adjust=True,
        )

        if df.empty or len(df) < 2:
            return result

        # Normaliza MultiIndex de colunas (yfinance >= 0.2.x para ticker único)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.droplevel(1)

        # Normaliza índice com timezone para permitir comparações de data
        if getattr(df.index, "tz", None) is not None:
            df.index = df.index.tz_localize(None)

        # Preço de fechamento mais recente
        current_price = float(df["Close"].iloc[-1])

        for period_key, config in PERIODS.items():
            target_date = end - timedelta(days=config["days"])

            # Filtra linhas anteriores à data alvo e pega a mais recente
            past_rows = df[df.index <= target_date.strftime("%Y-%m-%d")]
            if past_rows.empty:
                continue

            past_price = float(past_rows["Close"].iloc[-1])

            if past_price and past_price != 0:
                change = ((current_price - past_price) / past_price) * 100
                result[period_key] = round(change, 2)

    except Exception as e:
        # Falha silenciosa — retorna Nones, o front trata
        pass

    return result
