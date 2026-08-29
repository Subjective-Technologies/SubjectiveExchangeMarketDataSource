import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from subjective_abstract_data_source_package import SubjectiveDataSource

from trading_contracts.market import normalize_market_event
from trading_contracts.plugin_support import BinancePublicClient, icon_for


class SubjectiveExchangeMarketDataSource(SubjectiveDataSource):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.client = BinancePublicClient(self._connection.get("base_url", "https://api.binance.com"))

    @classmethod
    def connection_schema(cls):
        return {"base_url": {"type": "url", "label": "Binance Base URL", "default": "https://api.binance.com"}}

    @classmethod
    def request_schema(cls):
        return {"symbol": {"type": "text", "label": "Symbol", "required": True}, "ticker": {"type": "object", "label": "Injected Ticker"}}

    @classmethod
    def output_schema(cls):
        return {"event": {"type": "object", "label": "Market Event"}, "error": {"type": "text", "label": "Error"}}

    @classmethod
    def icon(cls):
        return icon_for(__file__)

    def run(self, request):
        request = request or {}
        event = request.get("event") if isinstance(request.get("event"), dict) else {}
        symbol = str(request.get("symbol") or event.get("symbol") or "").upper()
        if not symbol:
            return {"event": None, "error": "symbol is required"}
        try:
            ticker = request.get("ticker") or self.client.ticker(symbol)
            book = request.get("book_ticker") or self.client.book_ticker(symbol)
            event = normalize_market_event({**ticker, **book, "symbol": symbol}, source="exchange_market_rest")
            return {"event": event, "error": ""}
        except Exception as exc:
            return {"event": None, "error": str(exc)}
