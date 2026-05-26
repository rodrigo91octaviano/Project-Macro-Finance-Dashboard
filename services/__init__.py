# services/__init__.py
from .forex_service   import get_usd_brl
from .gold_service    import get_gold_usd, get_gold_brl
from .oil_service     import get_oil_usd
from .crypto_service  import get_crypto_prices, CRYPTOS
from .indices_service import get_all_indices, INDICES, COUNTRIES
from .history_service import get_historical_changes, PERIODS
