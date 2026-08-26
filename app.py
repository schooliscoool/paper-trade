import streamlit as st

from config import DB_PATH
from services.market_data import get_market_data_for_watchlist, get_sample_market_data
from services.persistence_service import (
    add_watchlist_symbol,
    load_stock_price_captures,
    load_transactions,
    load_watchlist,
    remove_stock_price_capture,
    save_stock_price_capture,
    remove_watchlist_symbol,
    save_portfolio_snapshot,
    save_state,
    save_trade,
)
from services.portfolio_service import apply_transaction, build_portfolio_summary

st.set_page_config(page_title="Indian Paper Trader", page_icon="📈", layout="wide")

if "transactions" not in st.session_state:
    st.session_state.transactions = load_transactions(DB_PATH)
if "starting_cash" not in st.session_state:
    state = load_transactions(DB_PATH, state_only=True)
    st.session_state.starting_cash = state["starting_cash"]
if "cash_balance" not in st.session_state:
    state = load_transactions(DB_PATH, state_only=True)
    st.session_state.cash_balance = state["cash_balance"]
if "watchlist" not in st.session_state:
    st.session_state.watchlist = load_watchlist(DB_PATH)

st.title("Indian Paper Trading Platform")
st.caption("A simple paper-trading dashboard for Indian equities built around the MVP spec.")

with st.sidebar:
    st.header("Settings")
    st.session_state.starting_cash = st.number_input(
        "Starting Cash",
        min_value=1000.0,
        value=st.session_state.starting_cash,
        step=1000.0,
    )
    if st.session_state.cash_balance == 0:
        st.session_state.cash_balance = st.session_state.starting_cash

    st.subheader("Manage Watchlist")
    new_symbol = st.text_input("Add Symbol", value="", key="watchlist_symbol").upper()
    new_company = st.text_input("Company Name", value="", key="watchlist_company")
    if st.button("Add to Watchlist") and new_symbol:
        add_watchlist_symbol(DB_PATH, new_symbol, new_company or new_symbol)
        st.session_state.watchlist = load_watchlist(DB_PATH)
        st.success(f"Added {new_symbol} to the watchlist.")

    st.subheader("Place a trade")
    symbol = st.text_input("Symbol", value="RELIANCE").upper()
    transaction_type = st.selectbox("Side", ["BUY", "SELL"])
    quantity = st.number_input("Quantity", min_value=1, value=1, step=1)
    price = st.number_input("Price", min_value=1.0, value=100.0, step=1.0)
    if st.button("Submit Order"):
        st.session_state.transactions, st.session_state.cash_balance = apply_transaction(
            st.session_state.transactions,
            st.session_state.cash_balance,
            symbol=symbol,
            transaction_type=transaction_type,
            quantity=int(quantity),
            price=float(price),
        )
        save_trade(DB_PATH, {
            "symbol": symbol,
            "transaction_type": transaction_type,
            "quantity": int(quantity),
            "price": float(price),
        })
        save_state(DB_PATH, st.session_state.starting_cash, st.session_state.cash_balance)
        st.success(f"{transaction_type} order submitted for {quantity} shares of {symbol}.")

# Load market data for the current watchlist (live when possible)
try:
    market_data = get_market_data_for_watchlist(st.session_state.watchlist)
except Exception:
    market_data = get_sample_market_data()
current_prices = {row["symbol"]: row.get("current_price") for row in market_data}
summary = build_portfolio_summary(
    st.session_state.transactions,
    current_prices,
    starting_cash=st.session_state.starting_cash,
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Cash Balance", f"₹{summary['cash_balance']:.2f}")
col2.metric("Portfolio Value", f"₹{summary['portfolio_value']:.2f}")
col3.metric("Today's P/L", f"₹{summary['today_pnl']:.2f}")
col4.metric("Overall P/L", f"₹{summary['overall_pnl']:.2f}")

st.subheader("Watchlist")
# Merge current market prices into the persisted watchlist for display
market_map = {row["symbol"]: row for row in market_data}
merged_watchlist = []
for item in st.session_state.watchlist:
    sym = item.get("symbol") or item.get("ticker")
    company = item.get("company") or item.get("script_name") or ""
    md = market_map.get(sym, {})
    merged = {
        "symbol": sym,
        "company": company.strip(),
        "current_price": md.get("current_price", None),
        "previous_close": md.get("previous_close", None),
        "closing_price_1": md.get("closing_price_1", None),
        "closing_price_2": md.get("closing_price_2", None),
        "closing_price_3": md.get("closing_price_3", None),
        "week52_high": md.get("week52_high", None),
        "week52_low": md.get("week52_low", None),
    }
    merged_watchlist.append(merged)

if merged_watchlist:
    st.dataframe(
        merged_watchlist,
        column_config={
            "closing_price_1": st.column_config.NumberColumn("Close (1 day ago)", format="₹%.2f"),
            "closing_price_2": st.column_config.NumberColumn("Close (2 days ago)", format="₹%.2f"),
            "closing_price_3": st.column_config.NumberColumn("Close (3 days ago)", format="₹%.2f"),
        },
    )
else:
    st.info("No symbols in the watchlist yet.")

for item in list(st.session_state.watchlist):
    sym = item.get("symbol") or item.get("ticker")
    current_price = market_map.get(sym, {}).get("current_price")
    col1, col2, col3 = st.columns([2, 1, 1])
    col1.write(f"{sym} - {item.get('company') or item.get('script_name') or ''}")
    if col2.button("Store price", key=f"store_{sym}", disabled=current_price is None):
        save_stock_price_capture(DB_PATH, sym, current_price)
        st.success(f"Stored {sym} at ₹{current_price:.2f}.")
    if col3.button(f"Remove {sym}", key=f"remove_{sym}"):
        remove_watchlist_symbol(DB_PATH, sym)
        st.session_state.watchlist = load_watchlist(DB_PATH)
        st.rerun()

# Manual refresh control (fetch live prices again)
if st.button("Refresh Prices"):
    try:
        st.session_state.market_data = get_market_data_for_watchlist(st.session_state.watchlist)
    except Exception:
        st.session_state.market_data = get_sample_market_data()
    st.rerun()

st.subheader("Portfolio")
st.dataframe(summary["holdings"])

st.subheader("Transaction History")
st.dataframe(st.session_state.transactions)

st.subheader("Stored Price History")
stored_price_captures = load_stock_price_captures(DB_PATH)
if stored_price_captures:
    st.dataframe(
        stored_price_captures,
        column_config={
            "stock_name": "Stock",
            "price": st.column_config.NumberColumn("Price", format="₹%.2f"),
            "captured_at": "Stored at",
            "id": None,
        },
        hide_index=True,
    )
    for capture in stored_price_captures:
        capture_col, remove_col = st.columns([5, 1])
        capture_col.write(
            f"{capture['stock_name']} - ₹{capture['price']:.2f} - {capture['captured_at']}"
        )
        if remove_col.button("Remove", key=f"remove_capture_{capture['id']}"):
            remove_stock_price_capture(DB_PATH, capture["id"])
            st.rerun()
else:
    st.info("No stored prices yet.")

save_portfolio_snapshot(DB_PATH, summary["holdings"])
