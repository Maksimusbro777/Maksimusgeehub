cd ~/DevProjects/Learning
cat > lesson12.py << 'EOF'
def show_menu():
    print("=== МОЙ ПОМОЩНИК ===")
    print("1 — Учёба")
    print("2 — Код")
    print("3 — Игры")
    print("4 — Обычный чат")
    print("0 — Выход")

show_menu()
choice = input("Выбери режим: ")

if choice == "1":
    print("Режим Учёба")
elif choice == "2":
    print("Режим Код")
elif choice == "3":
    print("Режим Игры")
elif choice == "4":
    print("Обычный чат")
elif choice == "0":
    print("Выход")
else:
    print("Неизвестный режим")
EOF
