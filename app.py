"""
app.py
------
Macro Dashboard Rodrigo — Visão Macro Global
Widgets personalizáveis: arraste, redimensione e reordene seções.

Executar:
    streamlit run app.py
"""

import copy
import streamlit as st
from datetime import datetime

try:
    from streamlit_sortables import sort_items
    HAS_SORTABLES = True
except ImportError:
    HAS_SORTABLES = False

from services import (
    get_usd_brl, get_gold_usd, get_gold_brl,
    get_crypto_prices,
    get_all_indices,
    get_oil_usd,
    PERIODS,
)

# ─────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO DA PÁGINA
# ─────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Macro Dashboard Rodrigo",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────────────────────────
# CSS GLOBAL
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

.stApp {
    background: #0d1117;
    font-family: 'Inter', sans-serif;
    color: #c9d1d9;
}
.block-container { padding: 1.5rem 2rem 3rem; max-width: 1600px; }
h1,h2,h3 { color: #e6edf3 !important; }

/* ── Header ── */
.dash-title {
    font-size: 1.4rem; font-weight: 700;
    color: #e6edf3; letter-spacing: -0.02em;
}
.dash-subtitle { font-size: 0.75rem; color: #6e7681; margin-top:2px; font-family:'JetBrains Mono',monospace; }
.dash-ts { font-size: 0.72rem; color: #484f58; font-family:'JetBrains Mono',monospace; }

/* ── Section header ── */
.section-header {
    display:flex; align-items:center; gap:8px;
    margin: 1.6rem 0 1rem;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #21262d;
}
.section-icon { font-size:1rem; }
.section-title { font-size:0.75rem; font-weight:600; letter-spacing:0.12em; text-transform:uppercase; color:#8b949e; }
.section-count { font-size:0.65rem; color:#484f58; font-family:'JetBrains Mono',monospace; margin-left:auto; }

/* ── Grid de cards ── */
.cards-row {
    display: grid;
    gap: 12px;
    margin-bottom: 0.5rem;
}
.cards-row-1 { grid-template-columns: repeat(1, 1fr); }
.cards-row-2 { grid-template-columns: repeat(2, 1fr); }
.cards-row-3 { grid-template-columns: repeat(3, 1fr); }
.cards-row-4 { grid-template-columns: repeat(4, 1fr); }
.cards-row-5 { grid-template-columns: repeat(5, 1fr); }

/* ── Card base ── */
.asset-card {
    background: #161b22;
    border: 1px solid #21262d;
    border-radius: 8px;
    padding: 1rem 1.1rem 0.9rem;
    position: relative;
    transition: border-color 0.15s;
}
.asset-card:hover { border-color: #30363d; }

/* ── Tamanho COMPACTO ── */
.size-compact .asset-card      { padding: 0.55rem 0.75rem 0.5rem; }
.size-compact .card-price      { font-size: 1.05rem !important; }
.size-compact .card-div,
.size-compact .periods-grid,
.size-compact .card-price-sub  { display: none; }
.size-compact .card-header     { margin-bottom: 0.25rem; }

/* ── Tamanho GRANDE ── */
.size-large .asset-card  { padding: 1.4rem 1.5rem 1.3rem; }
.size-large .card-price  { font-size: 1.9rem !important; }
.size-large .card-name   { font-size: 0.82rem !important; }
.size-large .val-pos,
.size-large .val-neg,
.size-large .val-neu     { font-size: 0.72rem; }

/* ── Cabeçalho do card ── */
.card-header { display:flex; align-items:center; gap:8px; margin-bottom:0.6rem; }
.card-icon   { font-size:1.2rem; line-height:1; flex-shrink:0; }
.card-name   { font-size:0.71rem; font-weight:600; color:#8b949e; letter-spacing:0.05em; text-transform:uppercase; }
.card-symbol { font-size:0.6rem; color:#484f58; font-family:'JetBrains Mono',monospace; margin-left:auto; }
.card-source { font-size:0.55rem; color:#30363d; font-family:'JetBrains Mono',monospace; position:absolute; top:0.5rem; right:0.7rem; }

/* ── Preço ── */
.card-price     { font-size:1.4rem; font-weight:600; color:#e6edf3; font-family:'JetBrains Mono',monospace; letter-spacing:-0.02em; line-height:1.1; }
.card-price-sub { font-size:0.68rem; color:#484f58; font-family:'JetBrains Mono',monospace; margin-top:2px; margin-bottom:0.65rem; min-height:1rem; }

/* ── Divider ── */
.card-div { height:1px; background:#21262d; margin:0.55rem 0; }

/* ── Períodos ── */
.periods-grid  { display:grid; grid-template-columns:repeat(3,1fr); gap:5px 8px; }
.period-item   { display:flex; flex-direction:column; gap:2px; }
.period-label  { font-size:0.57rem; color:#484f58; font-family:'JetBrains Mono',monospace; letter-spacing:0.04em; }

.bar-wrap { height:4px; background:#21262d; border-radius:2px; overflow:hidden; }
.bar-pos  { height:100%; border-radius:2px; background:linear-gradient(90deg,#1a7f37,#2ea043); }
.bar-neg  { height:100%; border-radius:2px; background:linear-gradient(90deg,#b91c1c,#da3633); }
.bar-neu  { height:4px; background:#21262d; border-radius:2px; }

.val-pos { font-size:0.61rem; color:#3fb950; font-family:'JetBrains Mono',monospace; font-weight:600; }
.val-neg { font-size:0.61rem; color:#f85149; font-family:'JetBrains Mono',monospace; font-weight:600; }
.val-neu { font-size:0.61rem; color:#484f58; font-family:'JetBrains Mono',monospace; }

/* ── Botões ── */
.stButton>button {
    background:#21262d !important; border:1px solid #30363d !important;
    color:#c9d1d9 !important; font-family:'Inter',sans-serif !important;
    font-size:0.75rem !important; font-weight:500 !important;
    padding:0.35rem 1rem !important; border-radius:6px !important;
}
.stButton>button:hover { background:#30363d !important; }

/* ── Watermark ── */
.watermark {
    position: fixed;
    bottom: 24px;
    right: 28px;
    font-size: 0.7rem;
    color: rgba(139,148,158,0.12);
    font-family: 'JetBrains Mono', monospace;
    letter-spacing: 0.2em;
    pointer-events: none;
    z-index: 9999;
    font-weight: 700;
    text-transform: uppercase;
    user-select: none;
    white-space: nowrap;
}

/* ── Misc ── */
[data-testid="stMetric"] { display:none; }
footer { display:none; }
.stSpinner>div { border-top-color:#2ea043 !important; }
::-webkit-scrollbar { width:5px; height:5px; }
::-webkit-scrollbar-track { background:#0d1117; }
::-webkit-scrollbar-thumb { background:#30363d; border-radius:3px; }
</style>
""", unsafe_allow_html=True)

# Marca d'água
st.markdown('<div class="watermark">RODRIGO OCTAVIANO</div>', unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# METADADOS VISUAIS DOS ATIVOS
# ─────────────────────────────────────────────────────────────────
ASSET_META = {
    "usd_brl":   {"icon": "💵", "label": "Dólar Americano", "symbol": "USD/BRL"},
    "gold_usd":  {"icon": "🥇", "label": "Ouro",            "symbol": "XAU/USD"},
    "gold_brl":  {"icon": "🥇", "label": "Ouro em BRL",     "symbol": "XAU/BRL"},
    "oil":       {"icon": "🛢️", "label": "Petróleo WTI",    "symbol": "WTI/USD"},
    "bitcoin":   {"icon": "₿",  "label": "Bitcoin",         "symbol": "BTC"},
    "ethereum":  {"icon": "⟠",  "label": "Ethereum",        "symbol": "ETH"},
    "solana":    {"icon": "◎",  "label": "Solana",          "symbol": "SOL"},
    "ripple":    {"icon": "✕",  "label": "XRP",             "symbol": "XRP"},
    "usd-coin":  {"icon": "🔵", "label": "USD Coin",        "symbol": "USDC"},
    "^BVSP":     {"icon": "🏦", "label": "Ibovespa",        "symbol": "IBOV 🇧🇷"},
    "IFIX.SA":   {"icon": "🏘️", "label": "IFIX",            "symbol": "FII 🇧🇷"},
    "^GSPC":     {"icon": "📈", "label": "S&P 500",         "symbol": "SPX 🇺🇸"},
    "^IXIC":     {"icon": "💻", "label": "Nasdaq",          "symbol": "NAS 🇺🇸"},
    "^DJI":      {"icon": "🏭", "label": "Dow Jones",       "symbol": "DJI 🇺🇸"},
    "^MERV":     {"icon": "🌎", "label": "Merval",          "symbol": "MERV 🇦🇷"},
    "000001.SS": {"icon": "🐉", "label": "Shanghai",        "symbol": "SSE 🇨🇳"},
    "^HSI":      {"icon": "🌐", "label": "Hang Seng",       "symbol": "HSI 🇭🇰"},
}


# ─────────────────────────────────────────────────────────────────
# CONFIGURAÇÃO DE WIDGETS
# ─────────────────────────────────────────────────────────────────
ITEM_LABELS = {
    "usd_brl":    "💵 Dólar (USD/BRL)",
    "gold_usd":   "🥇 Ouro (USD/oz)",
    "gold_brl":   "🥇 Ouro (BRL/oz)",
    "oil":        "🛢️ Petróleo WTI",
    "bitcoin":    "₿ Bitcoin",
    "ethereum":   "⟠ Ethereum",
    "solana":     "◎ Solana",
    "ripple":     "✕ XRP",
    "usd-coin":   "🔵 USD Coin",
    "^BVSP":      "🏦 Ibovespa 🇧🇷",
    "IFIX.SA":    "🏘️ IFIX 🇧🇷",
    "^GSPC":      "📈 S&P 500 🇺🇸",
    "^IXIC":      "💻 Nasdaq 🇺🇸",
    "^DJI":       "🏭 Dow Jones 🇺🇸",
    "^MERV":      "🌎 Merval 🇦🇷",
    "000001.SS":  "🐉 Shanghai 🇨🇳",
    "^HSI":       "🌐 Hang Seng 🇨🇳",
}
LABEL_TO_KEY = {v: k for k, v in ITEM_LABELS.items()}

SECTION_INFO = {
    "forex":   {"icon": "💱", "title": "Câmbio & Commodities", "subtitle": "USD/BRL · XAU · WTI"},
    "crypto":  {"icon": "🪙", "title": "Criptomoedas",         "subtitle": "BTC · ETH · SOL · XRP · USDC"},
    "indices": {"icon": "🌍", "title": "Índices de Mercado",   "subtitle": "🇧🇷 Brasil · 🇺🇸 EUA · 🇦🇷 Argentina · 🇨🇳 China"},
}

DEFAULT_SECTIONS = {
    "forex":   {"items": ["usd_brl", "gold_usd", "gold_brl", "oil"],                                        "size": "normal"},
    "crypto":  {"items": ["bitcoin", "ethereum", "solana", "ripple", "usd-coin"],                           "size": "normal"},
    "indices": {"items": ["^BVSP", "IFIX.SA", "^GSPC", "^IXIC", "^DJI", "^MERV", "000001.SS", "^HSI"],   "size": "normal"},
}
DEFAULT_ORDER  = ["forex", "crypto", "indices"]
CURRENCY_PREFIX = {"BRL": "R$ ", "USD": "$ ", "ARS": "$ ", "CNY": "¥ ", "HKD": "HK$ "}


# ─────────────────────────────────────────────────────────────────
# SESSION STATE — persiste ordem e tamanho durante a sessão
# ─────────────────────────────────────────────────────────────────
if "sections" not in st.session_state:
    st.session_state.sections = copy.deepcopy(DEFAULT_SECTIONS)
if "section_order" not in st.session_state:
    st.session_state.section_order = DEFAULT_ORDER.copy()
if "edit_mode" not in st.session_state:
    st.session_state.edit_mode = False


# ─────────────────────────────────────────────────────────────────
# FUNÇÕES DE FORMATAÇÃO
# ─────────────────────────────────────────────────────────────────
def fmt_price(value: float, prefix: str = "$", decimals: int = 2) -> str:
    if value >= 1_000_000:
        return f"{prefix}{value:,.0f}"
    return f"{prefix}{value:,.{decimals}f}"


def fmt_large(value: float) -> str:
    if value >= 1e12: return f"${value/1e12:.2f}T"
    if value >= 1e9:  return f"${value/1e9:.2f}B"
    if value >= 1e6:  return f"${value/1e6:.2f}M"
    return f"${value:,.0f}"


def _period_item_html(change, label: str) -> str:
    if change is None:
        return (
            f'<div class="period-item">'
            f'<span class="period-label">{label}</span>'
            f'<div class="bar-neu"></div>'
            f'<span class="val-neu">—</span>'
            f'</div>'
        )
    width = min(abs(change) * 2, 100)
    if change > 0:
        bar = f'<div class="bar-wrap"><div class="bar-pos" style="width:{width:.1f}%"></div></div>'
        val = f'<span class="val-pos">+{change:.2f}%</span>'
    elif change < 0:
        bar = f'<div class="bar-wrap"><div class="bar-neg" style="width:{width:.1f}%"></div></div>'
        val = f'<span class="val-neg">{change:.2f}%</span>'
    else:
        bar = '<div class="bar-neu"></div>'
        val = '<span class="val-neu">0.00%</span>'
    return (
        f'<div class="period-item">'
        f'<span class="period-label">{label}</span>'
        f'{bar}{val}'
        f'</div>'
    )


def build_card_html(
    asset_key: str,
    price_str: str,
    price_sub: str = "",
    history: dict = None,
    source: str = "",
) -> str:
    meta = ASSET_META.get(asset_key, {"icon": "📊", "label": asset_key, "symbol": ""})
    history = history or {}
    periods_html = "".join(
        _period_item_html(history.get(pk), pv["label"])
        for pk, pv in PERIODS.items()
    )
    sub_html = price_sub if price_sub else "&nbsp;"
    src_html = f'<span class="card-source">{source}</span>' if source else ""
    return (
        f'<div class="asset-card">'
        f'{src_html}'
        f'<div class="card-header">'
        f'  <span class="card-icon">{meta["icon"]}</span>'
        f'  <span class="card-name">{meta["label"]}</span>'
        f'  <span class="card-symbol">{meta["symbol"]}</span>'
        f'</div>'
        f'<div class="card-price">{price_str}</div>'
        f'<div class="card-price-sub">{sub_html}</div>'
        f'<div class="card-div"></div>'
        f'<div class="periods-grid">{periods_html}</div>'
        f'</div>'
    )


def render_cards_row(cards: list, n_cols: int, size: str = "normal") -> None:
    n = min(n_cols, max(1, len(cards)))
    if n > 5:
        n = 4  # Para sets grandes, 4 colunas com wrapping automático
    size_class = f"size-{size}" if size != "normal" else ""
    cards_html = "".join(build_card_html(**c) for c in cards)
    row_class  = f"cards-row cards-row-{n} {size_class}".strip()
    st.markdown(f'<div class="{row_class}">{cards_html}</div>', unsafe_allow_html=True)


def section_header(icon: str, title: str, subtitle: str = "") -> None:
    count_html = f'<span class="section-count">{subtitle}</span>' if subtitle else ""
    st.markdown(
        f'<div class="section-header">'
        f'<span class="section-icon">{icon}</span>'
        f'<span class="section-title">{title}</span>'
        f'{count_html}'
        f'</div>',
        unsafe_allow_html=True,
    )


# ─────────────────────────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────────────────────────
now_str = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

col_title, col_actions = st.columns([3, 2])
with col_title:
    st.markdown(
        '<div class="dash-title">📊 Macro Dashboard Rodrigo</div>'
        '<div class="dash-subtitle">Visão Macro Global — Forex · Commodities · Cripto · Índices</div>',
        unsafe_allow_html=True,
    )
with col_actions:
    ac1, ac2, ac3 = st.columns([2, 1, 1])
    with ac1:
        st.markdown(
            f'<div class="dash-ts" style="padding-top:8px;text-align:right">🕐 {now_str}</div>',
            unsafe_allow_html=True,
        )
    with ac2:
        if st.button("↺ Atualizar"):
            st.cache_data.clear()
            st.rerun()
    with ac3:
        edit_label = "✓ Fechar" if st.session_state.edit_mode else "⚙️ Widgets"
        if st.button(edit_label, key="btn_edit"):
            st.session_state.edit_mode = not st.session_state.edit_mode
            st.rerun()

st.markdown("<div style='height:0.3rem'></div>", unsafe_allow_html=True)


# ─────────────────────────────────────────────────────────────────
# PAINEL DE PERSONALIZAÇÃO (edit mode)
# ─────────────────────────────────────────────────────────────────
if st.session_state.edit_mode:
    with st.expander("⚙️  Personalizar Dashboard", expanded=True):

        # ── Arrastar cards entre seções ───────────────────────────
        if not HAS_SORTABLES:
            st.warning(
                "Instale `streamlit-sortables` para arrastar cards: "
                "`pip install streamlit-sortables`"
            )
        else:
            st.markdown("**Arraste os cards para reorganizar ou mover entre seções:**")
            groups_in = [
                {
                    "header": f"{SECTION_INFO[s]['icon']} {SECTION_INFO[s]['title']}",
                    "items":  [ITEM_LABELS.get(k, k) for k in st.session_state.sections[s]["items"]],
                }
                for s in st.session_state.section_order
            ]
            groups_out = sort_items(groups_in, multi_containers=True, key="sort_cards")

            for i, s in enumerate(st.session_state.section_order):
                new_items = [LABEL_TO_KEY.get(lbl, lbl) for lbl in groups_out[i]["items"]]
                st.session_state.sections[s]["items"] = new_items

        st.divider()

        # ── Reordenar seções (↑ ↓) ───────────────────────────────
        st.markdown("**Ordem das seções:**")
        for i, s in enumerate(st.session_state.section_order):
            info = SECTION_INFO[s]
            col_lbl, col_up, col_dn = st.columns([6, 1, 1])
            with col_lbl:
                st.markdown(f"{info['icon']} **{info['title']}**")
            with col_up:
                if i > 0 and st.button("↑", key=f"sec_up_{s}"):
                    order = st.session_state.section_order
                    order[i], order[i - 1] = order[i - 1], order[i]
                    st.rerun()
            with col_dn:
                if i < len(st.session_state.section_order) - 1 and st.button("↓", key=f"sec_dn_{s}"):
                    order = st.session_state.section_order
                    order[i], order[i + 1] = order[i + 1], order[i]
                    st.rerun()

        st.divider()

        # ── Tamanho dos cards por seção ───────────────────────────
        st.markdown("**Tamanho dos cards por seção:**")
        size_options = {"P — Compacto": "compact", "M — Normal": "normal", "G — Grande": "large"}
        size_cols = st.columns(len(st.session_state.section_order))
        for i, s in enumerate(st.session_state.section_order):
            info = SECTION_INFO[s]
            with size_cols[i]:
                st.caption(f"{info['icon']} {info['title']}")
                current_size = st.session_state.sections[s].get("size", "normal")
                radio_index  = next(
                    (j for j, v in enumerate(size_options.values()) if v == current_size), 1
                )
                chosen = st.radio(
                    "tamanho",
                    options=list(size_options.keys()),
                    index=radio_index,
                    key=f"size_radio_{s}",
                    label_visibility="collapsed",
                )
                st.session_state.sections[s]["size"] = size_options[chosen]

        st.divider()

        # ── Reset ─────────────────────────────────────────────────
        if st.button("↺  Resetar ao padrão"):
            st.session_state.sections     = copy.deepcopy(DEFAULT_SECTIONS)
            st.session_state.section_order = DEFAULT_ORDER.copy()
            st.rerun()


# ─────────────────────────────────────────────────────────────────
# CARREGAMENTO DOS DADOS
# ─────────────────────────────────────────────────────────────────
with st.spinner("Carregando dados de mercado..."):
    forex_data  = get_usd_brl()
    gold_data   = get_gold_usd()
    oil_data    = get_oil_usd()
    crypto_data = get_crypto_prices()
    indices     = get_all_indices()


# ─────────────────────────────────────────────────────────────────
# BUILDER DE CARDS — mapeia item_key → dict de card
# ─────────────────────────────────────────────────────────────────
def get_card(item_key: str) -> dict | None:
    if item_key == "usd_brl":
        if not forex_data:
            return None
        return dict(
            asset_key="usd_brl",
            price_str=fmt_price(forex_data["price"], "R$ ", 4),
            history=forex_data.get("history"),
            source=forex_data.get("source", ""),
        )

    if item_key == "gold_usd":
        if not gold_data:
            return None
        return dict(
            asset_key="gold_usd",
            price_str=fmt_price(gold_data["price"], "$ "),
            price_sub="por onça troy",
            history=gold_data.get("history"),
            source=gold_data.get("source", ""),
        )

    if item_key == "gold_brl":
        if not gold_data or not forex_data:
            return None
        brl = get_gold_brl(gold_data["price"], forex_data["price"])
        return dict(
            asset_key="gold_brl",
            price_str=fmt_price(brl, "R$ ", 0),
            price_sub="por onça troy",
            history=gold_data.get("history"),
            source="calculado",
        )

    if item_key == "oil":
        if not oil_data:
            return None
        return dict(
            asset_key="oil",
            price_str=fmt_price(oil_data["price"], "$ "),
            price_sub="por barril (WTI)",
            history=oil_data.get("history"),
            source=oil_data.get("source", ""),
        )

    if item_key in crypto_data:
        coin = crypto_data[item_key]
        p    = coin["price"]
        if p >= 1000:
            ps = fmt_price(p, "$ ", 2)
        elif p >= 1:
            ps = fmt_price(p, "$ ", 3)
        else:
            ps = fmt_price(p, "$ ", 5)
        sub = fmt_large(coin["market_cap"]) if coin.get("market_cap", 0) > 0 else ""
        return dict(
            asset_key=item_key,
            price_str=ps,
            price_sub=f"MktCap {sub}" if sub else "",
            history=coin.get("history"),
            source=coin.get("source", ""),
        )

    if item_key in indices:
        idx    = indices[item_key]
        prefix = CURRENCY_PREFIX.get(idx.get("currency", "USD"), "$ ")
        dec    = 0 if idx["price"] > 1000 else 2
        return dict(
            asset_key=item_key,
            price_str=fmt_price(idx["price"], prefix, dec),
            history=idx.get("history"),
            source="yfinance",
        )

    return None


# ─────────────────────────────────────────────────────────────────
# RENDERIZA SEÇÕES NA ORDEM DA SESSION STATE
# ─────────────────────────────────────────────────────────────────
for section_key in st.session_state.section_order:
    sec  = st.session_state.sections[section_key]
    info = SECTION_INFO[section_key]
    size = sec.get("size", "normal")

    section_header(info["icon"], info["title"], info["subtitle"])

    cards = [c for k in sec["items"] if (c := get_card(k)) is not None]

    if cards:
        n      = len(cards)
        n_cols = min(n, 5) if n <= 5 else 4
        render_cards_row(cards, n_cols=n_cols, size=size)


# ─────────────────────────────────────────────────────────────────
# RODAPÉ
# ─────────────────────────────────────────────────────────────────
st.markdown("""
<div style="margin-top:2.5rem;padding-top:1rem;border-top:1px solid #21262d;
            text-align:center;font-size:0.63rem;color:#484f58;
            font-family:'JetBrains Mono',monospace;letter-spacing:0.08em;">
    FONTES: yfinance · CoinGecko · AwesomeAPI · gold-api.com &nbsp;|&nbsp;
    CACHE: cripto 1min · forex 5min · ouro/petróleo/índices 10min · histórico 1h
    <br/>© Rodrigo Octaviano · Macro Dashboard
</div>
""", unsafe_allow_html=True)
