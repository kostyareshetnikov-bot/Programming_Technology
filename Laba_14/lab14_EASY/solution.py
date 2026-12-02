"Вариант 1. Площадь прямоугольника."

def rectangle_area(a, b):

    for side in (a, b):
        if isinstance(side, bool) or not isinstance(side, (int, float)):
            raise TypeError("Side must be a number")
    breakpoint()
    # Правильный вариантя: if a <= 0 or b <= 0:
    if a < 0 or b < 0:
        raise ValueError("Sides must be positive")
    return a * b
