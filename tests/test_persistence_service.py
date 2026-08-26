from services.persistence_service import (
    add_watchlist_symbol,
    load_transactions,
    load_watchlist,
    remove_watchlist_symbol,
    save_state,
    save_trade,
    save_portfolio_snapshot,
    load_stock_price_captures,
    remove_stock_price_capture,
    save_stock_price_capture,
)


def test_persistence_round_trip_for_transactions_and_state(tmp_path):
    db_path = tmp_path / "paper_trader.db"

    save_trade(db_path, {"symbol": "RELIANCE", "transaction_type": "BUY", "quantity": 2, "price": 2500.0})
    save_state(db_path, starting_cash=100000.0, cash_balance=95000.0)
    save_portfolio_snapshot(
        db_path,
        [
            {
                "symbol": "RELIANCE",
                "quantity": 2,
                "average_purchase_price": 2500.0,
                "maximum_purchase_price": 2500.0,
                "minimum_purchase_price": 2500.0,
                "current_price": 2600.0,
                "unrealized_pnl": 200.0,
            }
        ],
    )

    transactions = load_transactions(db_path)
    state = load_transactions(db_path, state_only=True)

    assert len(transactions) == 1
    assert transactions[0]["symbol"] == "RELIANCE"
    assert state["cash_balance"] == 95000.0
    assert state["starting_cash"] == 100000.0


def test_watchlist_add_and_remove_round_trip(tmp_path):
    db_path = tmp_path / "paper_trader.db"

    add_watchlist_symbol(db_path, "RELIANCE", "Reliance Industries")
    add_watchlist_symbol(db_path, "TCS", "Tata Consultancy Services")

    watchlist = load_watchlist(db_path)
    assert [item["symbol"] for item in watchlist] == ["RELIANCE", "TCS"]

    remove_watchlist_symbol(db_path, "TCS")
    watchlist = load_watchlist(db_path)
    assert [item["symbol"] for item in watchlist] == ["RELIANCE"]


def test_stock_price_capture_stores_name_price_and_timestamp(tmp_path):
    db_path = tmp_path / "paper_trader.db"

    save_stock_price_capture(db_path, "reliance", 2700.5)

    captures = load_stock_price_captures(db_path)
    assert captures[0]["stock_name"] == "RELIANCE"
    assert captures[0]["price"] == 2700.5
    assert captures[0]["captured_at"]

    remove_stock_price_capture(db_path, captures[0]["id"])

    assert load_stock_price_captures(db_path) == []
