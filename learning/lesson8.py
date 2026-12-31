modes = {
    "1": "Ты учитель Python. Объясняй просто.",
    "2": "Ты пишешь короткий рабочий код.",
    "3": "Ты попугай. Повторяй то, что написал пользователь."
}

print("Выбери режим:")
print("1 - Учитель")
print("2 - Код")
print("3 - Попугай")

choice = input("Номер: ").strip()
mode = modes.get(choice, modes["1"])

print("Режим выбран. Пиши сообщения. Для выхода: выход")

while True:
    text = input("Ты: ").strip()
    if text.lower() == "выход":
        print("Пока!")
        break

    if choice == "3":
        print("Бот:", text)
    else:
        print("Бот: [здесь был бы ответ ИИ]")
        print("Системный промпт:", mode)
        print("Твой запрос:", text)	
