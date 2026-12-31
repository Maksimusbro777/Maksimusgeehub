"""Уроки и тесты. Формат:
LANGS[id] = dict(name, mono, color, tagline, lessons=[{title,text,code}], quiz=[{q,options,correct,why}])
"""

LANGS = {
    "python": {
        "name": "Python", "mono": "Py", "color": "#3776AB",
        "tagline": "Самый дружелюбный старт: веб, данные, ИИ, автоматизация",
        "lessons": [
            {"title": "Переменные и вывод",
             "text": "Переменная — коробка с именем. В Python не нужно указывать тип: присвоил значение — тип появился сам. print() выводит текст и значения на экран.",
             "code": 'name = "Аня"\nage = 21\nprint(name, "запустила код в", 2026)\n# Аня запустила код в 2026'},
            {"title": "Списки и циклы",
             "text": "Список хранит несколько значений под одним именем. Цикл for проходит по всем элементам по очереди — главный инструмент обработки данных.",
             "code": "langs = ['Python', 'Go', 'Rust']\nfor lang in langs:\n    print('Изучаю:', lang)"},
            {"title": "Функции",
             "text": "Функция — именованный кусок кода, который можно вызывать много раз. Входные данные называются аргументами, результат возвращается словом return.",
             "code": "def greet(name):\n    return f'Привет, {name}!'\n\nprint(greet('Макс'))  # Привет, Макс!"},
            {"title": "Словари и классы",
             "text": "Словарь (dict) связывает ключи со значениями: user['xp']. Класс описывает шаблон объектов — например, ученика с именем и очками опыта.",
             "code": "class Student:\n    def __init__(self, name):\n        self.name = name\n        self.xp = 0\n\ns = Student('Аня')\ns.xp += 10"},
        ],
        "quiz": [
            {"q": "Что выведет print(2 + 2 * 3)?", "options": ["12", "8", "9", "Ошибка"], "correct": 1,
             "why": "Умножение выполняется раньше сложения: 2 + 6 = 8."},
            {"q": "Какая строка создаёт список?", "options": ["x = (1, 2)", "x = [1, 2]", "x = {1, 2}", "x = <1, 2>"], "correct": 1,
             "why": "Квадратные скобки — синтаксис списка."},
            {"q": "Что делает ключевое слово return?", "options": ["Печатает значение", "Завершает цикл", "Возвращает значение из функции", "Создаёт переменную"], "correct": 2,
             "why": "return передаёт результат вызывающему коду."},
        ],
    },
    "javascript": {
        "name": "JavaScript", "mono": "JS", "color": "#E8B900",
        "tagline": "Язык веба: сайты, приложения и Telegram WebApp",
        "lessons": [
            {"title": "Переменные let и const",
             "text": "const — значение нельзя переприсвоить, let — можно. var устарел, его не используем. В JS есть динамическая типизация, как в Python.",
             "code": "const botName = 'SenseiCode';\nlet xp = 10;\nxp += 15;  // 25\nconsole.log(botName, xp);"},
            {"title": "Функции-стрелки",
             "text": "Стрелочная функция — короткий синтаксис: параметры в скобках, => и тело. Пример из WebApp: клик по кнопке вызывает обработчик.",
             "code": "const greet = (name) => `Привет, ${name}!`;\nconsole.log(greet('Аня'));"},
            {"title": "Массивы и map",
             "text": "map() проходит по массиву и возвращает НОВЫЙ массив с преобразованными элементами — не меняет оригинал. Идеально для рендера карточек уроков.",
             "code": "const langs = ['Python', 'Java', 'Go'];\nconst upper = langs.map(l => l.toUpperCase());\n// ['PYTHON', 'JAVA', 'GO']"},
            {"title": "DOM и события",
             "text": "document.querySelector находит элемент на странице, addEventListener ловит клик. Так устроены все кнопки в нашем WebApp.",
             "code": "document.querySelector('#btn').addEventListener('click', () => {\n  alert('Урок пройден! +10 XP');\n});"},
        ],
        "quiz": [
            {"q": "Чем const отличается от let?", "options": ["const быстрее", "const нельзя переприсвоить", "const только для строк", "Ничем"], "correct": 1,
             "why": "const запрещает переприсвоение значения."},
            {"q": "Что вернёт [1,2,3].map(x => x * 2)?", "options": ["[1,2,3]", "6", "[2,4,6]", "Ошибка"], "correct": 2,
             "why": "map применяет функцию к каждому элементу."},
            {"q": "Как вывести текст в консоль браузера?", "options": ["print()", "echo()", "console.log()", "alert() — только он"], "correct": 2,
             "why": "console.log() — стандартный вывод для отладки."},
        ],
    },
    "java": {
        "name": "Java", "mono": "Ja", "color": "#E76F00",
        "tagline": "Корпоративный стандарт: Android, банки, серверы",
        "lessons": [
            {"title": "Класс и main",
             "text": "В Java всё живёт в классах. Точка входа — метод main. Программа компилируется в байт-код и запускается на JVM — на любой ОС одинаково.",
             "code": "public class Hello {\n    public static void main(String[] args) {\n        System.out.println('Привет!');\n    }\n}"},
            {"title": "Типы и переменные",
             "text": "Java строго типизирована: у каждой переменной тип указан явно int, String, boolean. Компилятор ловит ошибки типов ещё до запуска.",
             "code": "int xp = 10;\nString name = 'Аня';\nboolean active = true;"},
            {"title": "Циклы и массивы",
             "text": "Цикл for с счётчиком, улучшенный for-each для массивов и коллекций. ArrayList — изменяемый массив из стандартной библиотеки.",
             "code": "String[] langs = {'Java', 'Kotlin', 'Go'};\nfor (String lang : langs) {\n    System.out.println(lang);\n}"},
            {"title": "Классы и объекты",
             "text": "Класс описывает объект: поля (данные) и методы (поведение). new Student('Аня') создаёт объект — экземпляр класса.",
             "code": "class Student {\n    String name;\n    int xp;\n    Student(String n) { name = n; }\n}"},
        ],
        "quiz": [
            {"q": "С чего начинается любая Java-программа?", "options": ["С функции start()", "С метода main", "С импорта пакета", "С комментария"], "correct": 1,
             "why": "JVM ищет точку входа public static void main."},
            {"q": "Какой тип у значения true?", "options": ["bool", "boolean", "True", "int"], "correct": 1,
             "why": "В Java логический тип называется boolean."},
            {"q": "Что делает ключевое слово new?", "options": ["Создаёт объект", "Удаляет объект", "Импортирует класс", "Компилирует код"], "correct": 0,
             "why": "new выделяет память и создаёт экземпляр класса."},
        ],
    },
    "c": {
        "name": "C", "mono": "C", "color": "#5C8DBC",
        "tagline": "Фундамент: операционные системы, драйверы, embedded",
        "lessons": [
            {"title": "Первая программа",
             "text": "Программа на C начинается с main(). #include <stdio.h> подключает библиотеку ввода-вывода, printf печатает текст. В конце return 0 — успех.",
             "code": '#include <stdio.h>\n\nint main(void) {\n    printf("Привет из C!\\n");\n    return 0;\n}'},
            {"title": "Переменные и типы",
             "text": "В C тип выбирается при объявлении: int — целое, float — дробное, char — символ. Закончи каждое объявление точкой с запятой.",
             "code": "int xp = 10;\nfloat progress = 0.75;\nchar grade = 'A';"},
            {"title": "Циклы и условия",
             "text": "if/else выбирает ветку, for повторяет блок. Скобки { } объединяют несколько операторов в один блок.",
             "code": "for (int i = 1; i <= 3; i++) {\n    printf('Урок %d\\n', i);\n}"},
            {"title": "Функции и указатели",
             "text": "Указатель хранит адрес переменной. * получает значение по адресу. Через указатели функции могут менять данные вызывающего кода.",
             "code": "int xp = 10;\nint *p = &xp;   // адрес xp\n*p += 15;      // xp стало 25"},
        ],
        "quiz": [
            {"q": "С какой функции начинается программа на C?", "options": ["start()", "begin()", "main()", "run()"], "correct": 2,
             "why": "Точка входа — main()."},
            {"q": "Что печатает printf?", "options": ["В файл автоматически", "На экран (stdout)", "Только в отладчик", "Ничего без ошибок"], "correct": 1,
             "why": "printf пишет в стандартный вывод."},
            {"q": "Что хранит указатель?", "options": ["Копию значения", "Адрес переменной", "Тип данных", "Имя функции"], "correct": 1,
             "why": "Указатель — адрес, а не само значение."},
        ],
    },
    "cpp": {
        "name": "C++", "mono": "C+", "color": "#00599C",
        "tagline": "Скорость и контроль: игры, движки, высоконагруженные системы",
        "lessons": [
            {"title": "Привет, мир на C++",
             "text": "C++ добавляет к C классы и ссылки. std::cout — поток вывода, std::endl переводит строку. Подключаем <iostream>.",
             "code": "#include <iostream>\n\nint main() {\n    std::cout << 'Привет, C++!' << std::endl;\n    return 0;\n}"},
            {"title": "Ссылки и auto",
             "text": "Ссылка — второе имя переменной, менять ссылку нельзя. auto позволяет компилятору самому вывести тип из значения.",
             "code": "int xp = 10;\nint &ref = xp;\nref += 15;      // xp = 25\nauto name = 'Аня';  // тип выведен сам"},
            {"title": "Классы",
             "text": "Класс объединяет данные и методы. public — доступно снаружи, private — только внутри класса. Конструктор создаёт объект.",
             "code": "class Student {\npublic:\n    int xp = 0;\n};\nStudent s;\ns.xp += 10;"},
            {"title": "std::vector",
             "text": "vector — умный массив из стандартной библиотеки: растёт сам, знает свой размер. push_back добавляет элемент в конец.",
             "code": "#include <vector>\nstd::vector<int> scores = {10, 20};\nscores.push_back(30);  // {10, 20, 30}"},
        ],
        "quiz": [
            {"q": "Что выводит std::cout?", "options": ["В файл", "На экран", "В сеть", "В переменную"], "correct": 1,
             "why": "cout — стандартный поток вывода."},
            {"q": "Чем ссылка отличается от указателя?", "options": ["Ссылку нельзя переприсвоить на другой объект", "Ссылка быстрее всегда", "Указатель не хранит адрес", "Ничем"], "correct": 0,
             "why": "Ссылка привязана к объекту навсегда."},
            {"q": "Зачем нужен std::vector?", "options": ["Для графики", "Динамический массив", "Для потоков", "Для сети"], "correct": 1,
             "why": "vector сам управляет размером массива."},
        ],
    },
    "go": {
        "name": "Go", "mono": "Go", "color": "#00ADD8",
        "tagline": "Простота и скорость: серверы, микросервисы, DevOps",
        "lessons": [
            {"title": "Язык за 100 слов",
             "text": "Go намеренно маленький: около 25 ключевых слов. package main + func main — минимальный скелет программы.",
             "code": "package main\n\nimport 'fmt'\n\nfunc main() {\n\tfmt.Println('Привет, Go!')\n}"},
            {"title": "Короткие объявления :=",
             "text": "Оператор := объявляет переменную и выводит тип одним движением. := нельзя использовать без новых переменных.",
             "code": "xp := 10\nname := 'Аня'\nxp += 15"},
            {"title": "Функции и возврат нескольких значений",
             "text": "Функция может вернуть несколько значений сразу — фишка Go. Проверка ошибки выглядит как if err != nil.",
             "code": "func add(a, b int) (int, error) {\n\treturn a + b, nil\n}"},
            {"title": "Горутины",
             "text": "Горутина — лёгкий поток: go func() запускает код параллельно. Тысячи горутин не пугают рантайм в отличие от потоков ОС.",
             "code": "go func() {\n\tfmt.Println('параллельно!')\n}()"},
        ],
        "quiz": [
            {"q": "Что делает := ?", "options": ["Сравнивает значения", "Объявляет переменную с выводом типа", "Присваивает в чужие поля", "Ошибка синтаксиса"], "correct": 1,
             "why": ":= — короткое объявление переменной."},
            {"q": "Что запускает код в горутине?", "options": ["stream", "async", "go", "spawn"], "correct": 2,
             "why": "Ключевое слово go запускает горутину."},
            {"q": "Сколько значений может вернуть функция Go?", "options": ["Только одно", "До трёх", "Несколько", "Ни одного"], "correct": 2,
             "why": "Go разрешает множественный возврат, например (результат, ошибка)."},
        ],
    },
    "rust": {
        "name": "Rust", "mono": "Rs", "color": "#DEA584",
        "tagline": "Скорость C без null и гонок данных: системное ПО нового поколения",
        "lessons": [
            {"title": "let и неизменяемость",
             "text": "Переменные в Rust по умолчанию неизменяемы. Нужно менять — напиши mut явно. Компилятор не даст случайно испортить данные.",
             "code": "let xp = 10;\nlet mut bonus = 15;\nbonus += xp;\nprintln!('{bonus}');  // 25"},
            {"title": "Владение (ownership)",
             "text": "У каждого значения один владелец. Передал строку в функцию — потерял доступ к ней. Так Rust гарантирует безопасность без сборщика мусора.",
             "code": "let name = String::from('Аня');\nlet copy = name;      // владение перешло\n// println!('{name}'); // ошибка компилятора"},
            {"title": "match вместо switch",
             "text": "match сравнивает значение с шаблонами и проверяет все ветки: непокрытый случай — ошибка компиляции. Безопасно по построению.",
             "code": "let level = match xp {\n    0..=99 => 'новичок',\n    _ => 'прокачан',\n};"},
            {"title": "Result и ошибка",
             "text": "Вместо исключений — тип Result: Ok(значение) или Err(ошибка). Оператор ? пробрасывает ошибку наверх одной строкой.",
             "code": "fn load() -> Result<i32, String> {\n    Ok(42)\n}"},
        ],
        "quiz": [
            {"q": "Что значит mut у переменной?", "options": ["Множественное владение", "Переменная изменяемая", "Модуль", "Мутабельный поток"], "correct": 1,
             "why": "mut явно разрешает изменять значение."},
            {"q": "Зачем нужен ownership?", "options": ["Для скорости сети", "Безопасность памяти без GC", "Для красоты кода", "Для тестов"], "correct": 1,
             "why": "Правила владения исключают висячие указатели и гонки."},
            {"q": "Что делает оператор ? в функции с Result?", "options": ["Спрашивает ввод", "Пробрасывает ошибку вызывающему", "Создаёт цикл", "Печатает значение"], "correct": 1,
             "why": "? распаковывает Ok или возвращает Err наверх."},
        ],
    },
    "swift": {
        "name": "Swift", "mono": "Sw", "color": "#F05138",
        "tagline": "Родной язык Apple: iOS, macOS, watchOS",
        "lessons": [
            {"title": "let и var",
             "text": "let — константа, var — изменяемая переменная. Swift выводит типы сам, но может показать их записью String, Int.",
             "code": "let appName = 'LangBot'\nvar xp = 10\nxp += 15  // 25"},
            {"title": "Интерполяция строк",
             "text": "Вставляй значения прямо в строку через \\(значение). Читаемее конкатенации через +.",
             "code": "let name = 'Аня'\nprint('Привет, \\(name)! Уровень: \\(xp)')"},
            {"title": "Опционалы",
             "text": "Опционал ? означает 'значение или nil'. Развёрнуть можно безопасно: if let unwrapping = value { ... }.",
             "code": "var nickname: String? = 'Coder'\nif let nick = nickname {\n    print(nick)\n}"},
            {"title": "SwiftUI и View",
             "text": "Экран в SwiftUI — структура View с телом body. Изменение @State перерисовывает интерфейс автоматически — как наш Liquid Glass WebApp.",
             "code": "struct ContentView: View {\n    @State var xp = 0\n    var body: some View {\n        Text('XP: \\(xp)')\n    }\n}"},
        ],
        "quiz": [
            {"q": "Что создаёт let?", "options": ["Переменную", "Константу", "Цикл", "Класс"], "correct": 1,
             "why": "let — неизменяемое значение."},
            {"q": "Что означает String? в Swift?", "options": ["Вопрос в строке", "Опциональная строка (или nil)", "Массив строк", "Строка с ?"], "correct": 1,
             "why": "Знак ? делает тип опциональным."},
            {"q": "Что происходит при изменении @State в SwiftUI?", "options": ["Приложение перезапускается", "View перерисовывается", "Ничего", "Компилируется заново"], "correct": 1,
             "why": "SwiftUI автоматически обновляет интерфейс."},
        ],
    },
    "kotlin": {
        "name": "Kotlin", "mono": "Kt", "color": "#7F52FF",
        "tagline": "Современная Java для Android и серверов от JetBrains",
        "lessons": [
            {"title": "val и var",
             "text": "val — только чтение (как final в Java), var — обычная переменная. Почти всё в Kotlin — val: меньше багов.",
             "code": "val appName = 'LangBot'\nvar xp = 10\nxp += 15"},
            {"title": "Null-safety",
             "text": "Тип String? допускает null, String — нет. Компилятор ловит NullPointerException на этапе сборки, а не в проде.",
             "code": "var nickname: String? = null\nprintln(nickname?.length)  // null безопасно"},
            {"title": "data class",
             "text": "data class автоматически создаёт equals, hashCode и copy. Идеален для моделей данных: урок, пользователь, результат теста.",
             "code": "data class Lesson(val title: String, val xp: Int)\nval first = Lesson('Старт', 10)"},
            {"title": "Функции одной строкой",
             "text": "Функция с одним выражением пишется без return и скобок: fun add(a: Int, b: Int) = a + b.",
             "code": "fun greet(name: String) = 'Привет, $name!'\nprintln(greet('Аня'))"},
        ],
        "quiz": [
            {"q": "Что такое val?", "options": ["Изменяемая переменная", "Значение только для чтения", "Функция", "Модуль"], "correct": 1,
             "why": "val нельзя переприсвоить."},
            {"q": "Что означает String? ?", "options": ["Строка-вопрос", "Допускает null", "Массив", "Ошибка"], "correct": 1,
             "why": "? разрешает null на уровне типов."},
            {"q": "Что генерирует data class?", "options": ["Только конструктор", "equals/hashCode/toString автоматически", "Интерфейс", "Тесты"], "correct": 1,
             "why": "data class берёт рутину на себя."},
        ],
    },
    "sql": {
        "name": "SQL", "mono": "SQL", "color": "#336791",
        "tagline": "Язык баз данных: запросы, таблицы, отчёты",
        "lessons": [
            {"title": "SELECT — чтение",
             "text": "SELECT выбирает столбцы, FROM — таблицу, WHERE — условие. Порядок чтения не равен порядку записи: пишем SELECT ... FROM ... WHERE ...",
             "code": "SELECT name, xp\nFROM users\nWHERE xp >= 100\nORDER BY xp DESC;"},
            {"title": "INSERT и UPDATE",
             "text": "INSERT добавляет строки, UPDATE меняет существующие. Всегда фильтруй UPDATE условием WHERE — иначе изменишь всю таблицу.",
             "code": "INSERT INTO users (name, xp) VALUES ('Аня', 10);\nUPDATE users SET xp = xp + 15 WHERE name = 'Аня';"},
            {"title": "JOIN — связь таблиц",
             "text": "Один пользователь — много строк прогресса. JOIN склеивает таблицы по ключу user_id и даёт полную картину одним запросом.",
             "code": "SELECT u.name, p.lang, p.lesson\nFROM users u\nJOIN progress p ON p.user_id = u.id;"},
            {"title": "Агрегаты GROUP BY",
             "text": "COUNT, SUM, AVG сводят строки в итоги. GROUP BY делает итог отдельно по каждой группе — например, XP по языкам.",
             "code": "SELECT lang, COUNT(*) AS lessons\nFROM progress\nGROUP BY lang;"},
        ],
        "quiz": [
            {"q": "Какой запрос выбирает все столбцы?", "options": ["SELECT ALL", "SELECT *", "GET *", "SHOW ALL"], "correct": 1,
             "why": "* — все столбцы таблицы."},
            {"q": "Что произойдёт с UPDATE без WHERE?", "options": ["Ошибка всегда", "Изменятся все строки", "Ничего", "Удалится таблица"], "correct": 1,
             "why": "Без условия обновляется вся таблица — классическая авария."},
            {"q": "Для чего нужен JOIN?", "options": ["Для сортировки", "Связать данные разных таблиц по ключу", "Для индексов", "Для бэкапа"], "correct": 1,
             "why": "JOIN объединяет связанные строки."},
        ],
    },
}

ORDER = ["python", "javascript", "java", "c", "cpp", "go", "rust", "swift", "kotlin", "sql"]


def get(lang_id):
    return LANGS.get(lang_id)


def total_lessons(lang_id):
    lang = LANGS.get(lang_id)
    return len(lang["lessons"]) if lang else 0


# Премиум-уроки 5-8 (подписка 50⭐): добавляем к бесплатным 1-4, помечаем premium=True
try:
    from premium_lessons import EXTRA as _EXTRA

    for _lid, _extra in _EXTRA.items():
        if _lid in LANGS:
            for _les in _extra:
                _les = dict(_les)
                _les["premium"] = True
                LANGS[_lid]["lessons"].append(_les)
except Exception as _e:  # премиум-модуль опционален
    print("[lessons] premium_lessons не подключился:", _e)
