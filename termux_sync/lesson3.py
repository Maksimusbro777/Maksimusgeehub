age = int(input("Сколько тебе лет? "))

if age < 18:
    print("Ты ещё несовершеннолетний")
elif age < 60:
    print("Ты взрослый")
else:
    print("Ты пенсионер")
