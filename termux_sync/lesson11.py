def show_menu():
    print("=== МОЙ ПОМОЩНИК ===")
    print("1 — Учёба")
    print("2 — Код")
    print("3 — Игры")
    print("4 — Обычный чат")
    print("0 — Выход")

def greet(name):
    return f"Привет, {name}! Я твой помощник."

print(greet("Макс"))
show_menu()
