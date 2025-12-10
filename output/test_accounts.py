import unittest
from accounts import (
    Account,
    TransactionType,
    InvalidTransactionError,
    InsufficientFundsError,
    UnknownSymbolError,
    InsufficientHoldingsError,
)

class TestAccount(unittest.TestCase):
    def test_initial_state(self):
        acc = Account("tester", 1000.0)
        self.assertEqual(acc.cash_balance, 1000.0)
        self.assertEqual(acc.initial_deposit, 1000.0)
        self.assertEqual(len(acc.transactions), 1)
        self.assertEqual(acc.transactions[0].tx_type, TransactionType.DEPOSIT)
        self.assertEqual(acc.transactions[0].amount, 1000.0)

    def test_deposit_and_withdraw_logging(self):
        acc = Account("tester", 1000.0)
        acc.deposit(500.0)
        self.assertEqual(acc.cash_balance, 1500.0)
        self.assertEqual(len(acc.transactions), 2)
        self.assertEqual(acc.transactions[-1].tx_type, TransactionType.DEPOSIT)
        self.assertEqual(acc.transactions[-1].amount, 500.0)
        acc.withdraw(200.0)
        self.assertEqual(acc.cash_balance, 1300.0)
        self.assertEqual(len(acc.transactions), 3)
        self.assertEqual(acc.transactions[-1].tx_type, TransactionType.WITHDRAWAL)
        self.assertEqual(acc.transactions[-1].amount, 200.0)

    def test_withdraw_insufficient_funds(self):
        acc = Account("u", 100.0)
        with self.assertRaises(InsufficientFundsError):
            acc.withdraw(200.0)

    def test_buy_and_holdings(self):
        acc = Account("u", 1000.0)
        acc.buy("AAPL", 4)  # 4 * 150 = 600
        self.assertEqual(acc.cash_balance, 400.0)
        self.assertEqual(acc.holdings.get("AAPL"), 4)
        self.assertEqual(acc.transactions[-1].tx_type, TransactionType.BUY)
        self.assertEqual(acc.transactions[-1].symbol, "AAPL")
        self.assertAlmostEqual(acc.transactions[-1].price_at_transaction, 150.0)

    def test_buy_insufficient_funds(self):
        acc = Account("u", 1000.0)
        with self.assertRaises(InsufficientFundsError):
            acc.buy("AAPL", 10)  # 10 * 150 = 1500

    def test_buy_invalid_quantity(self):
        acc = Account("u", 1000.0)
        with self.assertRaises(InvalidTransactionError):
            acc.buy("AAPL", 0)

    def test_buy_unknown_symbol(self):
        acc = Account("u", 1000.0)
        with self.assertRaises(UnknownSymbolError):
            acc.buy("XYZ", 1)

    def test_sell_and_holdings_update(self):
        acc = Account("u", 1000.0)
        acc.buy("TSLA", 2)  # 2 * 200 = 400
        self.assertEqual(acc.cash_balance, 600.0)
        acc.sell("TSLA", 1)  # sell 1 @ 200 => +200
        self.assertEqual(acc.cash_balance, 800.0)
        self.assertEqual(acc.holdings.get("TSLA"), 1)
        self.assertEqual(acc.transactions[-1].tx_type, TransactionType.SELL)
        self.assertEqual(acc.transactions[-1].symbol, "TSLA")
        self.assertAlmostEqual(acc.transactions[-1].price_at_transaction, 200.0)

    def test_sell_insufficient_holdings(self):
        acc = Account("u", 1000.0)
        with self.assertRaises(InsufficientHoldingsError):
            acc.sell("AAPL", 1)

    def test_get_portfolio_value_and_profit_loss(self):
        acc = Account("u", 1000.0)
        acc.buy("AAPL", 2)  # 2*150=300
        # cash = 700, holdings value = 300, total = 1000
        self.assertAlmostEqual(acc.get_portfolio_value(), 1000.0)
        self.assertAlmostEqual(acc.get_profit_loss(), 0.0)

        acc.deposit(100.0)
        # cash = 800, total = 800, profit_loss = -200
        self.assertAlmostEqual(acc.get_portfolio_value(), 800.0)
        self.assertAlmostEqual(acc.get_profit_loss(), -200.0)

    def test_get_holdings_sorted(self):
        acc = Account("u", 0.0)
        acc.buy("GOOGL", 1)
        acc.buy("AAPL", 1)
        self.assertEqual(acc.get_holdings(), [("AAPL", 1), ("GOOGL", 1)])

    def test_list_transactions_copy(self):
        acc = Account("u", 1000.0)
        tx_list = acc.list_transactions()
        self.assertIsNot(tx_list, acc.transactions)
        # modifying the returned list should not affect internal list
        tx_list.pop()
        self.assertEqual(len(acc.transactions), 1)

    def test_serialize_transaction_structure(self):
        acc = Account("u", 1000.0)
        acc.buy("AAPL", 1)
        t = acc.transactions[-1]
        s = acc.serialize_transaction(t)
        self.assertIsInstance(s, dict)
        self.assertEqual(s["type"], t.tx_type.value)
        self.assertEqual(s["symbol"], t.symbol)
        self.assertEqual(s["quantity"], t.quantity)
        self.assertEqual(s["price_at_transaction"], t.price_at_transaction)
        self.assertEqual(s["amount"], t.amount)

    def test_init_negative_deposit_raises(self):
        with self.assertRaises(InvalidTransactionError):
            Account("bad", -100.0)

    def test_init_zero_deposit_allowed(self):
        acc = Account("zero", 0.0)
        self.assertEqual(acc.cash_balance, 0.0)
        self.assertEqual(len(acc.transactions), 1)
        self.assertEqual(acc.transactions[0].tx_type, TransactionType.DEPOSIT)

if __name__ == "__main__":
    unittest.main()