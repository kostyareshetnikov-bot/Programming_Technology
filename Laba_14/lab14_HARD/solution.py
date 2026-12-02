"""Вариант 16. Банковский счёт."""

class BankAccount:

    def __init__(self):
        self._balance = 0
        self._history = []

    @property
    def balance(self):
        return self._balance

    @staticmethod
    def _check_amount(amount):
        if isinstance(amount, bool) or not isinstance(amount, int) or amount <= 0:
            raise ValueError("Amount must be a positive integer")

    def deposit(self, amount):
        self._check_amount(amount)
        self._balance += amount
        self._history.append(("deposit", amount))

    def withdraw(self, amount):
        self._check_amount(amount)
        if amount > self._balance:
            raise ValueError("Insufficient funds")
        breakpoint()
         # правильный вариант: self._balance -= amount
        self._balance += amount
        self._history.append(("withdraw", amount))

    def history(self):
        return list(self._history)
