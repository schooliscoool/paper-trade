import pandas as pd

from services.market_data import _to_nse_ticker, get_live_market_data


class FakeTicker:
    info = {
        "regularMarketPrice": 105.0,
        "previousClose": 104.0,
    }

    def history(self, period, auto_adjust):
        return pd.DataFrame({"Close": [101.0, 102.0, 103.0]})


def test_nifty50_uses_nse_index_ticker():
    assert _to_nse_ticker("NIFTY50") == "^NSEI"
    assert _to_nse_ticker("NIFTY 50") == "^NSEI"


def test_stock_uses_nse_listing_ticker():
    assert _to_nse_ticker("RELIANCE") == "RELIANCE.NS"


def test_apollo_hospitals_alias_uses_correct_ticker():
    assert _to_nse_ticker("APPOLOHOSP") == "APOLLOHOSP.NS"
    assert _to_nse_ticker("APPOLO HOSPITALS") == "APOLLOHOSP.NS"


def test_apollo_hospitals_returns_price():
    row = get_live_market_data(["APPOLOHOSP"])[0]
    assert row["current_price"] is not None


def test_live_market_data_includes_three_recent_closing_prices(monkeypatch):
    monkeypatch.setattr("services.market_data.yf.Ticker", lambda ticker: FakeTicker())

    row = get_live_market_data(["RELIANCE"])[0]

    assert row["closing_price_1"] == 103.0
    assert row["closing_price_2"] == 102.0
    assert row["closing_price_3"] == 101.0
