from collections import defaultdict
from typing import Dict, List, Tuple


def build_portfolio_summary(transactions: List[dict], current_prices: Dict[str, float], starting_cash: float) -> Dict[str, object]:
    cash_balance = starting_cash
    holdings: Dict[str, Dict[str, float]] = {}

    for tx in transactions:
        symbol = tx["symbol"]
        quantity = tx["quantity"]
        price = tx["price"]
        if tx["transaction_type"].upper() == "BUY":
            cash_balance -= quantity * price
            if symbol not in holdings:
                holdings[symbol] = {"quantity": 0, "avg_cost": price, "highest_purchase": price, "lowest_purchase": price}
            holdings[symbol]["quantity"] += quantity
            holdings[symbol]["avg_cost"] = ((holdings[symbol]["quantity"] - quantity) * holdings[symbol]["avg_cost"] + quantity * price) / holdings[symbol]["quantity"]
            holdings[symbol]["highest_purchase"] = max(holdings[symbol]["highest_purchase"], price)
            holdings[symbol]["lowest_purchase"] = min(holdings[symbol]["lowest_purchase"], price)
        elif tx["transaction_type"].upper() == "SELL":
            cash_balance += quantity * price
            if symbol in holdings:
                holdings[symbol]["quantity"] -= quantity
                if holdings[symbol]["quantity"] <= 0:
                    holdings.pop(symbol, None)

    rows = []
    total_portfolio_value = 0.0
    total_cost_basis = 0.0
    for symbol, info in holdings.items():
        current_price = current_prices.get(symbol, 0.0)
        quantity = info["quantity"]
        avg_cost = info["avg_cost"]
        current_value = quantity * current_price
        unrealized_pnl = current_value - quantity * avg_cost
        total_portfolio_value += current_value
        total_cost_basis += quantity * avg_cost
        rows.append({
            "symbol": symbol,
            "quantity": quantity,
            "average_purchase_price": round(avg_cost, 2),
            "maximum_purchase_price": round(info["highest_purchase"], 2),
            "minimum_purchase_price": round(info["lowest_purchase"], 2),
            "current_price": round(current_price, 2),
            "unrealized_pnl": round(unrealized_pnl, 2),
        })

    return {
        "cash_balance": round(cash_balance, 2),
        "portfolio_value": round(total_portfolio_value, 2),
        "today_pnl": 0.0,
        "overall_pnl": round(total_portfolio_value - total_cost_basis, 2),
        "holdings": rows,
    }


def apply_transaction(transactions: List[dict], cash_balance: float, symbol: str, transaction_type: str, quantity: int, price: float) -> Tuple[List[dict], float]:
    updated_transactions = list(transactions)
    updated_transactions.append({
        "symbol": symbol.upper(),
        "transaction_type": transaction_type.upper(),
        "quantity": quantity,
        "price": price,
    })
    if transaction_type.upper() == "BUY":
        cash_balance -= quantity * price
    elif transaction_type.upper() == "SELL":
        cash_balance += quantity * price
    return updated_transactions, cash_balance
