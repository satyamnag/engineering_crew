from __future__ import annotations

import time
import gradio as gr

from accounts import Account, get_share_price, WalletError  # type: ignore


def fmt_tx(t):
    ts = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t.timestamp))
    symbol = t.symbol or ""
    qty = t.quantity if t.quantity is not None else ""
    price = f"{t.price_at_transaction:.2f}"
    amount = f"{t.amount:.2f}"
    return f"{ts} | {t.tx_type.value} | symbol={symbol} | qty={qty} | price={price} | amount={amount}"


def render_dashboard_values(acc: Account | None):
    if acc is None:
        return "", "", "", "", ""
    cash = f"${acc.cash_balance:.2f}"
    portfolio = f"${acc.get_portfolio_value():.2f}"
    profit_loss = f"${acc.get_profit_loss():.2f}"
    holdings_lines = "\n".join([f"{s}: {q}" for s, q in acc.get_holdings()]) or "None"
    transactions_lines = "\n".join([fmt_tx(t) for t in acc.list_transactions()]) or "None"
    return cash, portfolio, profit_loss, holdings_lines, transactions_lines


def create_account(username: str, initial_deposit: float, acc_state: gr.State):
    try:
        acc = Account(username, float(initial_deposit))
        status = f"Account created for '{username}' with initial balance ${float(initial_deposit):.2f}."
        cash, portfolio, pl, holdings_text, transactions_text = render_dashboard_values(acc)
        return status, acc, cash, portfolio, pl, holdings_text, transactions_text
    except Exception as e:
        return f"Error creating account: {e}", acc_state, "", "", "", "", ""  # type: ignore


def deposit_funds(amount: float, acc_state: gr.State):
    acc = acc_state
    if acc is None:
        return "No account. Please create one first.", acc_state, "", "", "", "", ""
    try:
        acc.deposit(float(amount))
        status = f"Deposited ${float(amount):.2f}."
    except WalletError as e:
        status = f"Error: {e}"
    except Exception as e:
        status = f"Error: {e}"
    cash, portfolio, pl, holdings_text, transactions_text = render_dashboard_values(acc)
    return status, acc, cash, portfolio, pl, holdings_text, transactions_text


def withdraw_funds(amount: float, acc_state: gr.State):
    acc = acc_state
    if acc is None:
        return "No account. Please create one first.", acc_state, "", "", "", "", ""
    try:
        acc.withdraw(float(amount))
        status = f"Withdrew ${float(amount):.2f}."
    except WalletError as e:
        status = f"Error: {e}"
    except Exception as e:
        status = f"Error: {e}"
    cash, portfolio, pl, holdings_text, transactions_text = render_dashboard_values(acc)
    return status, acc, cash, portfolio, pl, holdings_text, transactions_text


def buy_stock(symbol: str, quantity: int, acc_state: gr.State):
    acc = acc_state
    if acc is None:
        return "No account. Please create one first.", acc_state, "", "", "", "", ""
    try:
        acc.buy(symbol, int(quantity))
        status = f"Bought {quantity} shares of {symbol}."
    except WalletError as e:
        status = f"Error: {e}"
    except Exception as e:
        status = f"Error: {e}"
    cash, portfolio, pl, holdings_text, transactions_text = render_dashboard_values(acc)
    return status, acc, cash, portfolio, pl, holdings_text, transactions_text


def sell_stock(symbol: str, quantity: int, acc_state: gr.State):
    acc = acc_state
    if acc is None:
        return "No account. Please create one first.", acc_state, "", "", "", "", ""
    try:
        acc.sell(symbol, int(quantity))
        status = f"Sold {quantity} shares of {symbol}."
    except WalletError as e:
        status = f"Error: {e}"
    except Exception as e:
        status = f"Error: {e}"
    cash, portfolio, pl, holdings_text, transactions_text = render_dashboard_values(acc)
    return status, acc, cash, portfolio, pl, holdings_text, transactions_text


with gr.Blocks() as app:
    gr.Markdown("# Trading Account Demo (Gradio + Accounts)")

    acc_state = gr.State(None)

    with gr.Row():
        username_input = gr.Textbox(label="Username", placeholder="Enter username")
        initial_dep_input = gr.Number(label="Initial Deposit", value=1000.0, precision=2)
        create_btn = gr.Button("Create Account")

    status_box = gr.Textbox(label="Status", value="No account yet.", interactive=False)

    # Dashboard outputs
    cash_box = gr.Textbox(label="Cash Balance", interactive=False)
    portfolio_box = gr.Textbox(label="Portfolio Value", interactive=False)
    pl_box = gr.Textbox(label="Profit / Loss", interactive=False)
    holdings_box = gr.Textbox(label="Holdings", interactive=False, lines=4)
    transactions_box = gr.Textbox(label="Transactions", interactive=False, lines=8)

    with gr.Accordion("Actions", open=True):
        with gr.Row():
            dep_amount = gr.Number(label="Deposit Amount", value=0.0, precision=2)
            dep_btn = gr.Button("Deposit")

        with gr.Row():
            withdraw_amount = gr.Number(label="Withdraw Amount", value=0.0, precision=2)
            withdraw_btn = gr.Button("Withdraw")

        with gr.Row():
            symbol_buy = gr.Textbox(label="Buy Symbol", placeholder="e.g., AAPL")
            qty_buy = gr.Number(label="Quantity", value=1, precision=0)
            buy_btn = gr.Button("Buy")

        with gr.Row():
            symbol_sell = gr.Textbox(label="Sell Symbol", placeholder="e.g., AAPL")
            qty_sell = gr.Number(label="Quantity", value=1, precision=0)
            sell_btn = gr.Button("Sell")

    # Bind actions
    create_btn.click(create_account, inputs=[username_input, initial_dep_input, acc_state],
                     outputs=[status_box, acc_state, cash_box, portfolio_box, pl_box, holdings_box, transactions_box])

    dep_btn.click(deposit_funds, inputs=[dep_amount, acc_state],
                  outputs=[status_box, acc_state, cash_box, portfolio_box, pl_box, holdings_box, transactions_box])

    withdraw_btn.click(withdraw_funds, inputs=[withdraw_amount, acc_state],
                       outputs=[status_box, acc_state, cash_box, portfolio_box, pl_box, holdings_box, transactions_box])

    buy_btn.click(buy_stock, inputs=[symbol_buy, qty_buy, acc_state],
                  outputs=[status_box, acc_state, cash_box, portfolio_box, pl_box, holdings_box, transactions_box])

    sell_btn.click(sell_stock, inputs=[symbol_sell, qty_sell, acc_state],
                   outputs=[status_box, acc_state, cash_box, portfolio_box, pl_box, holdings_box, transactions_box])


if __name__ == "__main__":
    app.launch()