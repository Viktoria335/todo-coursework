# todo-pkg

**Управление задачами (to-do list) — CLI-утилита с JSON-хранилищем, приоритетами и иерархией задач.**

Курсовая работа: полноценный Python-пакет, устанавливаемый через `pip`, с консольной точкой входа `todo`.

- Версия: **1.0.0** (semver)
- Python: **>= 3.9**
- Лицензия: **MIT**
- Зависимости: **только стандартная библиотека**

---

## Краткое описание

`todo-pkg` — консольный менеджер задач. Позволяет добавлять задачи четырёх типов
(обычная, срочная, регулярная, повторяющаяся срочная), отмечать выполненные,
удалять, фильтровать по приоритету/дате/регулярному выражению и сортировать.
Данные хранятся в JSON-файле (по умолчанию `tasks.json`).

Пакет демонстрирует темы семестра: базовые структуры данных, функции
(`*args`/`**kwargs`), функциональное программирование (`map`/`filter`/`reduce`,
лямбды, декораторы), ООП (инкапсуляция, `@property`, наследование,
переопределение, полиморфизм, `@classmethod`, `super()`, композиция),
консольные утилиты (`argparse`, работа с файлами, обработка ошибок),
регулярные выражения. `sys` **не используется**.

---

## Установка

Требуется Python 3.9+ и `pip`.

```bash
# 1. Клонировать репозиторий
git clone https://github.com/<username>/todo-coursework.git
cd todo-coursework

# 2. Создать и активировать виртуальное окружение
python -m venv .venv
# Linux/macOS:
source .venv/bin/activate
# Windows (PowerShell):
# .venv\Scripts\Activate.ps1

# 3. Обновить pip и установить пакет
pip install --upgrade pip
pip install .

# (опционально) режим разработки:
# pip install -e .
```

После установки в активированном окружении доступна команда `todo`.

Проверка:
```bash
todo --help
pip show todo-pkg
```

Запуск без установки (из корня репозитория):
```bash
python -m todo_pkg --help
```

---

## Быстрый старт: все 5 функций

Ниже — по одной команде на каждую из пяти обязательных операций.
По умолчанию используется файл `tasks.json` в текущей директории.

### 1. Добавить задачу

```bash
# обычная
todo add "купить хлеб" --due 2026-12-10 --priority 3

# срочная (priority=5 по умолчанию)
todo add "позвонить в банк" --due 2026-12-07 --kind urgent

# регулярная (priority=3 по умолчанию)
todo add "полить цветы" --due 2026-12-08 --kind regular

# повторяющаяся срочная (repeat_every=30 дней)
todo add "оплатить интернет" --due 2026-12-01 --kind recurring --repeat 30
```

### 2. Отметить выполненной

```bash
todo complete 0
```

### 3. Удалить

```bash
# по индексу
todo remove --index 1

# по описанию (все совпадения, без учёта регистра)
todo remove --description "купить хлеб"
```

### 4. Фильтрация по приоритету/дате

```bash
# только приоритет 5
todo filter --priority 5

# только задачи на 2026-12-07
todo filter --date 2026-12-07

# комбинация: приоритет 5 и дата
todo filter --priority 5 --date 2026-12-07

# фильтрация по регулярному выражению + запись в файл
todo filter --regex "банк|интернет" --out urgent.txt
```

### 5. Сортировка

```bash
# по приоритету (по убыванию — по умолчанию)
todo sort --by priority

# по дате по возрастанию
todo sort --by date --ascending

# по приоритету и дате + статистика по приоритетам
todo sort --by both --stats
```

---

## Полный справочник CLI

```
usage: todo [-h] [--file FILE] {add,complete,remove,filter,sort} ...

Управление задачами (to-do list) — курсовая работа.

positional arguments:
  {add,complete,remove,filter,sort}
    add                 добавить задачу
    complete            отметить задачу выполненной
    remove              удалить задачу по индексу или описанию
    filter              фильтрация по приоритету/дате/regex
    sort                сортировка задач

options:
  -h, --help            показать это сообщение
  --file FILE           путь к JSON-файлу задач (по умолчанию tasks.json)
```

### `add`

```
todo add DESCRIPTION --due YYYY-MM-DD [--priority 1..5|МЕТКА]
         [--kind {task,urgent,regular,recurring}] [--repeat N]
```

| Аргумент | Описание |
|----------|----------|
| `DESCRIPTION` | Описание задачи (непустая строка) |
| `--due` | Дата в формате `YYYY-MM-DD` (обязательно) |
| `--priority` | Приоритет: число 1..5 или метка (`очень низкий`, `низкий`, `средний`, `высокий`, `критический`). По умолчанию 3 |
| `--kind` | Тип: `task` (по умолчанию), `urgent`, `regular`, `recurring` |
| `--repeat` | Период повтора в днях (только для `--kind recurring`) |

### `complete`

```
todo complete INDEX
```

`INDEX` — индекс задачи в файле (0-based). Список текущих индексов печатается
командой `sort` или `filter`.

### `remove`

```
todo remove (--index N | --description TEXT)
```

`--index` и `--description` взаимоисключающие, один обязателен.
`--description` удаляет все совпадения (без учёта регистра).

### `filter`

```
todo filter [--priority LEVEL] [--date YYYY-MM-DD] [--regex PATTERN] [--out FILE]
```

Все фильтры комбинируются через логическое И. Без `--out` результат
печатается в терминал.

### `sort`

```
todo sort [--by {priority,date,both}] [--ascending] [--stats]
```

- `--by priority` (по умолчанию) — по убыванию приоритета, при равенстве — по дате.
- `--by date` — по дате, при равенстве — по приоритету.
- `--by both` — по приоритету, затем по дате.
- `--ascending` — по возрастанию (по умолчанию — по убыванию).
- `--stats` — дополнительно печатает количество задач по каждому приоритету.

---

## Пример сессии

```bash
$ todo add "купить хлеб" --due 2026-12-10 --priority 3
[log] команда: add
[ok] добавлено: [ ] купить хлеб (до 2026-12-10, приоритет 3)
[ok] всего задач: 1 -> tasks.json

$ todo add "позвонить в банк" --due 2026-12-07 --kind urgent
[log] команда: add
[ok] добавлено: СРОЧНО! [ ] позвонить в банк (до 2026-12-07, приоритет 5)
[ok] всего задач: 2 -> tasks.json

$ todo sort --stats
[log] команда: sort
СРОЧНО! [ ] позвонить в банк (до 2026-12-07, приоритет 5)
[ ] купить хлеб (до 2026-12-10, приоритет 3)
[stats] по приоритетам:
  3 (средний): 1
  5 (критический): 1

$ todo complete 1
[log] команда: complete
[ok] выполнено: [x] купить хлеб (до 2026-12-10, приоритет 3)

$ todo filter --regex "банк"
[log] команда: filter
СРОЧНО! [ ] позвонить в банк (до 2026-12-07, приоритет 5)
[ok] найдено: 1
```

---

## Структура проекта

```
todo-coursework/
├── pyproject.toml          # метаданные, entry point, сборка
├── README.md               # этот файл
├── DOCS.md                 # полная документация по архитектуре и темам
├── RUN.md                  # пошаговая инструкция к запуску/публикации
├── LICENSE                 # MIT
└── src/
    └── todo_pkg/
        ├── __init__.py     # публичный API и __version__
        ├── __main__.py     # запуск `python -m todo_pkg`
        ├── cli.py          # argparse + декораторы + обработчики команд
        ├── task.py         # Task, UrgentTask, RegularTask, RecurringTask
        ├── task_list.py    # TaskList: композиция, JSON, фильтрация
        └── priority.py     # Priority, сортировка, map/filter/reduce
```

**Схема классов (кратко):**

```
Task ◄── UrgentTask ◄── RecurringTask
  ▲
  └──── RegularTask

TaskList ◆── list[Task]      (композиция)
Task     ◆── Priority        (композиция)
cli.main ──► TaskList ──► Task ──► Priority
```

---

## JSON-формат файла задач

```json
{
  "tasks": [
    {
      "kind": "task",
      "description": "купить хлеб",
      "due_date": "2026-12-10",
      "priority": 3,
      "done": false
    },
    {
      "kind": "urgent",
      "description": "позвонить в банк",
      "due_date": "2026-12-07",
      "priority": 5,
      "done": false,
      "urgent": true
    },
    {
      "kind": "recurring",
      "description": "оплатить интернет",
      "due_date": "2026-12-01",
      "priority": 5,
      "done": false,
      "urgent": true,
      "repeat_every": 30
    }
  ]
}
```

Файл читается/пишется автоматически. При отсутствии файла создаётся пустая
коллекция; при повреждённом JSON — понятная ошибка `[ошибка] некорректный JSON ...`.

---

## Разработка

```bash
# установка с dev-зависимостями (pytest)
pip install ".[dev]"

# запуск тестов (если добавлены в tests/)
pytest
```

Сборка дистрибутивов:

```bash
pip install build
python -m build
# dist/todo_pkg-1.0.0-py3-none-any.whl
# dist/todo_pkg-1.0.0.tar.gz
```

---

## Лицензия

Проект распространяется под лицензией **MIT**. См. файл [LICENSE](LICENSE).
