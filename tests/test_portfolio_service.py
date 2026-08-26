from services.portfolio_service import build_portfolio_summary, apply_transaction


def test_build_portfolio_summary_aggregates_holdings_and_pnl():
    transactions = [
        {"symbol": "RELIANCE", "transaction_type": "BUY", "quantity": 10, "price": 2500.0},
        {"symbol": "RELIANCE", "transaction_type": "BUY", "quantity": 5, "price": 2600.0},
    ]
    current_prices = {"RELIANCE": 2700.0}

    summary = build_portfolio_summary(transactions, current_prices, starting_cash=100000.0)

    assert summary["cash_balance"] == 100000.0 - (10 * 2500.0 + 5 * 2600.0)
    assert summary["portfolio_value"] == 15 * 2700.0
    assert summary["overall_pnl"] == 15 * 2700.0 - (10 * 2500.0 + 5 * 2600.0)


def test_apply_transaction_updates_cash_and_position():
    transactions = []
    cash_balance = 100000.0

    updated_transactions, updated_cash = apply_transaction(
        transactions,
        cash_balance,
        symbol="TCS",
        transaction_type="BUY",
        quantity=2,
        price=3500.0,
    )

    assert len(updated_transactions) == 1
    assert updated_cash == 100000.0 - 7000.0
    assert updated_transactions[0]["symbol"] == "TCS"
