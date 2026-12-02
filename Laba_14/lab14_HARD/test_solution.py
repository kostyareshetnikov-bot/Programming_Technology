import unittest

from solution import BankAccount


class BankAccountTests(unittest.TestCase):
    def setUp(self):
        # Новый счёт перед каждым тестом, чтобы тесты не зависели друг от друга
        self.account = BankAccount()

    def test_initial_balance(self):
        self.assertEqual(self.account.balance, 0)

    def test_deposit_and_withdraw(self):
        self.account.deposit(1000)
        self.account.withdraw(300)
        self.assertEqual(self.account.balance, 700)

    def test_withdraw_all(self):
        self.account.deposit(500)
        self.account.withdraw(500)
        self.assertEqual(self.account.balance, 0)

    def test_withdraw_more_than_balance(self):
        self.account.deposit(500)
        with self.assertRaises(ValueError):
            self.account.withdraw(501)
        self.assertEqual(self.account.balance, 500)

    def test_negative_or_zero_amount(self):
        with self.assertRaises(ValueError):
            self.account.deposit(0)
        with self.assertRaises(ValueError):
            self.account.deposit(-100)

    def test_not_integer_amount(self):
        with self.assertRaises(ValueError):
            self.account.deposit(10.5)
        with self.assertRaises(ValueError):
            self.account.deposit(True)

    # Творческое задание: история операций
    def test_history(self):
        self.account.deposit(1000)
        self.account.withdraw(200)
        self.assertEqual(
            self.account.history(),
            [("deposit", 1000), ("withdraw", 200)],
        )

    def test_failed_operation_not_in_history(self):
        self.account.deposit(100)
        with self.assertRaises(ValueError):
            self.account.withdraw(1000)
        self.assertEqual(self.account.history(), [("deposit", 100)])


if __name__ == "__main__":
    unittest.main()
