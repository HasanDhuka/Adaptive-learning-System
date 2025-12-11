import random


DIFFICULTIES = ("Easy", "Medium", "Hard")


def generate_puzzle(difficulty: str):
    op = _pick_operation(difficulty)
    if op == "+":
        a, b = _range_for(difficulty)
        return {
            "question": f"{a} + {b} = ",
            "answer": a + b,
            "difficulty": difficulty,
        }
    if op == "-":
        a, b = _range_for(difficulty)
        if a < b:
            a, b = b, a
        return {
            "question": f"{a} - {b} = ",
            "answer": a - b,
            "difficulty": difficulty,
        }
    if op == "*":
        a, b = _range_for(difficulty)
        return {
            "question": f"{a} × {b} = ",
            "answer": a * b,
            "difficulty": difficulty,
        }
    a, b = _range_for(difficulty)
    if a == 0:
        a = 1
    product = a * b
    return {
        "question": f"{product} ÷ {a} = ",
        "answer": product // a,
        "difficulty": difficulty,
    }


def _pick_operation(difficulty: str) -> str:
    if difficulty == "Easy":
        return random.choice(["+", "-"])
    if difficulty == "Medium":
        return random.choice(["+", "-", "*"])
    return random.choice(["+", "-", "*", "/"])


def _range_for(difficulty: str):
    if difficulty == "Easy":
        return random.randint(0, 10), random.randint(0, 10)
    if difficulty == "Medium":
        return random.randint(0, 12), random.randint(0, 12)
    return random.randint(3, 12), random.randint(3, 12)

