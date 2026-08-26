from typing import List, Dict

try:
    import yfinance as yf
except Exception:
    yf = None


def get_sample_market_data() -> List[Dict[str, float]]:
    return [
        {"symbol": "RELIANCE", "company": "Reliance Industries", "current_price": 2700.0, "previous_open": 2680.0, "previous_close": 2690.0, "closing_price_1": 2690.0, "closing_price_2": 2675.0, "closing_price_3": 2660.0, "week52_high": 3100.0, "week52_low": 2200.0, "pe_ratio": 25.4, "volume": 16000000, "market_cap": 1.9e12},
        {"symbol": "TCS", "company": "Tata Consultancy Services", "current_price": 3800.0, "previous_open": 3780.0, "previous_close": 3795.0, "closing_price_1": 3795.0, "closing_price_2": 3770.0, "closing_price_3": 3760.0, "week52_high": 4200.0, "week52_low": 3200.0, "pe_ratio": 32.1, "volume": 9000000, "market_cap": 1.3e12},
        {"symbol": "HDFCBANK", "company": "HDFC Bank", "current_price": 1680.0, "previous_open": 1665.0, "previous_close": 1675.0, "closing_price_1": 1675.0, "closing_price_2": 1660.0, "closing_price_3": 1650.0, "week52_high": 1800.0, "week52_low": 1400.0, "pe_ratio": 19.5, "volume": 12000000, "market_cap": 1.1e12},
    ]


def _to_nse_ticker(symbol: str) -> str:
    normalized = symbol.strip().upper()
    index_tickers = {
        "NIFTY50": "^NSEI",
        "NIFTY 50": "^NSEI",
        "NIFTY": "^NSEI",
    }
    if normalized in index_tickers:
        return index_tickers[normalized]
    stock_aliases = {
        "APPOLOHOSP": "APOLLOHOSP",
        "APPOLO HOSPITALS": "APOLLOHOSP",
    }
    normalized = stock_aliases.get(normalized, normalized)
    # yfinance uses <SYMBOL>.NS for NSE-listed stocks.
    if normalized.endswith(".NS"):
        return normalized
    return f"{normalized}.NS"


def get_live_market_data(symbols: List[str]) -> List[Dict[str, object]]:
    """Fetch live market data for the given list of Indian symbols using yfinance.

    Falls back to sample data when yfinance is unavailable or a symbol cannot be found.
    """
    if not symbols:
        return get_sample_market_data()

    if yf is None:
        return get_sample_market_data()

    results: List[Dict[str, object]] = []
    for sym in symbols:
        ticker = _to_nse_ticker(sym)
        try:
            tk = yf.Ticker(ticker)
            info = tk.info or {}
            history = tk.history(period="5d", auto_adjust=False)
            closing_prices = history["Close"].dropna().tolist()[-3:]
            closing_prices = list(reversed(closing_prices))
            current_price = info.get("regularMarketPrice") or info.get("previousClose")
            previous_open = info.get("regularMarketOpen")
            previous_close = info.get("previousClose")
            week52_high = info.get("fiftyTwoWeekHigh")
            week52_low = info.get("fiftyTwoWeekLow")
            pe_ratio = info.get("trailingPE") or info.get("forwardPE")
            volume = info.get("volume")
            market_cap = info.get("marketCap")
            company = info.get("shortName") or info.get("longName") or sym

            results.append(
                {
                    "symbol": sym,
                    "company": company,
                    "current_price": current_price,
                    "previous_open": previous_open,
                    "previous_close": previous_close,
                    "closing_price_1": closing_prices[0] if len(closing_prices) > 0 else None,
                    "closing_price_2": closing_prices[1] if len(closing_prices) > 1 else None,
                    "closing_price_3": closing_prices[2] if len(closing_prices) > 2 else None,
                    "week52_high": week52_high,
                    "week52_low": week52_low,
                    "pe_ratio": pe_ratio,
                    "volume": volume,
                    "market_cap": market_cap,
                }
            )
        except Exception:
            # On any failure, append a sample or minimal record
            results.append({"symbol": sym, "company": sym, "current_price": None})

    return results


def get_market_data_for_watchlist(watchlist: List[Dict[str, object]]) -> List[Dict[str, object]]:
    symbols = [item.get("symbol") or item.get("ticker") for item in watchlist]
    symbols = [s for s in symbols if s]
    if not symbols:
        return get_sample_market_data()
    return get_live_market_data(symbols)


def get_watchlist_market_data(symbols: List[str]) -> List[Dict[str, object]]:
    """Backward-compatible wrapper used by persistence layer: accepts a list of
    symbols and returns market-data records.
    """
    return get_live_market_data(symbols)
