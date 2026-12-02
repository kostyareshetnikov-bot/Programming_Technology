"""Вариант 8. Калькулятор."""

def calculate(a, op, b):
    
    if op == "+":
        return a + b
    if op == "-":
        breakpoint()
        # правильный вариант: return a - b
        return b - a
    if op == "*":
        return a * b
    if op == "/":
        if b == 0:
            raise ValueError("Division by zero")
        return a / b
    if op == "**":
        return a ** b
    raise ValueError("Unknown operation")
