# DOCS.md — документация проекта `todo-pkg`

Полная техническая документация курсовой работы: архитектура, связи классов,
иерархия наследования, описание модулей и функций, примеры использования
и таблица «тема семестра → где использована».

- Пакет: `todo-pkg`
- Версия: `1.0.0` (semver)
- Python: `>= 3.9`
- Лицензия: MIT
- Зависимости: только стандартная библиотека
- `sys` **не используется нигде**

---

## 1. Архитектура

### 1.1. Слои

```
┌─────────────────────────────────────────────────────────────┐
│  cli.py / __main__.py        (слой интерфейса)              │
│  argparse → обработчики → вывод/файл                        │
└───────────────┬─────────────────────────────────────────────┘
                │ вызывает
┌───────────────▼─────────────────────────────────────────────┐
│  task_list.py                (слой коллекции/хранилища)     │
│  TaskList: add/remove/find/filter/sort + JSON save/load     │
└───────────────┬─────────────────────────────┬───────────────┘
                │ композиция                  │ делегирует
┌───────────────▼─────────────┐  ┌────────────▼───────────────┐
│  task.py                    │  │  priority.py               │
│  Task + подклассы           │  │  Priority, sort_tasks,     │
│  (модель задачи)            │  │  filter_by_priority,       │
│                             │  │  count_by_priority         │
└───────────────┬─────────────┘  └────────────┬───────────────┘
                │ содержит                    │ принимает
                └────────────► Priority ◄─────┘
```

- **Слой модели** — `task.py`: один объект задачи, валидация, сериализация.
- **Слой коллекции** — `task_list.py`: список задач, поиск/фильтрация, JSON.
- **Слой приоритетов** — `priority.py`: значение приоритета и алгоритмы
  сортировки/агрегации, не зависящие от деталей задачи.
- **Слой интерфейса** — `cli.py`: разбор аргументов, декораторы, вывод.

Зависимости направлены **сверху вниз**: `cli → task_list → {task, priority}`.
`priority` зависит от `task` только для типизации (`Task` в сигнатурах), но
не создаёт задачи — это позволяет тестировать сортировку отдельно.

### 1.2. Поток данных (пример: `todo add`)

```
argv ──► argparse ──► args(Namespace)
                        │
                        ▼
                  cmd_add(args)  [@catch_errors @log_call]
                        │
                        ├─ _load_or_empty(args.file) ─► TaskList.load(path)
                        │                                  └─ Task.from_dict(kind→класс)
                        ├─ Task/UrgentTask/RegularTask/RecurringTask(...)
                        ├─ TaskList.add(task)
                        └─ TaskList.save(path) ─► json.dump([task.to_dict()...])
```

### 1.3. Дерево файлов

```
todo-coursework/
├── pyproject.toml
├── README.md
├── DOCS.md
├── RUN.md
├── LICENSE
└── src/
    └── todo_pkg/
        ├── __init__.py
        ├── __main__.py
        ├── cli.py
        ├── task.py
        ├── task_list.py
        └── priority.py
```

---

## 2. Связи классов

### 2.1. Композиция

| Композиция | Где | Что даёт |
|-----------|-----|----------|
| `TaskList ◆── list[Task]` | `TaskList._tasks` | Коллекция хранит разнотипные задачи; `save()` вызывает полиморфный `to_dict()` |
| `Task ◆── Priority` | `Task._priority` | Приоритет — самостоятельный валидируемый объект, а не «сырой» int |
| `cli.main ◆── TaskList` | `cli.py` | CLI создаёт/загружает `TaskList` на время команды |

### 2.2. Наследование

```
        Task
       ╱    ╲
UrgentTask  RegularTask
     │
RecurringTask
```

- `UrgentTask(Task)` — `priority=5` по умолчанию, префикс «СРОЧНО!».
- `RegularTask(Task)` — `priority=3` по умолчанию, префикс «Обычная:».
- `RecurringTask(UrgentTask)` — второй уровень, поле `repeat_every`,
  цепочка `super()` через два уровня.

### 2.3. Сводная диаграмма

```
                 Priority ◄────── Task ◄──── UrgentTask ◄──── RecurringTask
                    ▲               ▲
                    │               └──────── RegularTask
                    │
              TaskList ◆── list[Task]
                    ▲
                    │
                cli.main
```

---

## 3. Иерархия наследования: детали

### 3.1. Template Method в `Task.describe()`

```python
def describe(self):
    mark = "[x]" if self._done else "[ ]"
    prefix = self._prefix()          # хук — переопределяется подклассами
    head = f"{prefix} " if prefix else ""
    return f"{head}{mark} {self._description} (до {self._due_date}, ...)"
```

Подклассы переопределяют **только** `_prefix()`:

| Класс | `_prefix()` | Пример вывода |
|-------|-------------|---------------|
| `Task` | `""` | `[ ] купить хлеб (до ..., приоритет 3)` |
| `UrgentTask` | `"СРОЧНО!"` | `СРОЧНО! [ ] ...` |
| `RegularTask` | `"Обычная:"` | `Обычная: [ ] ...` |
| `RecurringTask` | `super()._prefix() + " (повтор)"` → `"СРОЧНО! (повтор)"` | `СРОЧНО! (повтор) [ ] ...` |

### 3.2. `super()` — где и зачем

| Место | Вызов | Результат |
|-------|-------|-----------|
| `UrgentTask.__init__` | `super().__init__(...)` | базовая валидация полей в `Task` |
| `RegularTask.__init__` | `super().__init__(...)` | то же |
| `RecurringTask.__init__` | `super().__init__(...)` | цепочка `RecurringTask → UrgentTask → Task` |
| `UrgentTask.to_dict` | `super().to_dict()` | базовый dict + `urgent=True` |
| `RecurringTask.to_dict` | `super().to_dict()` | dict от `UrgentTask` + `repeat_every` |
| `RecurringTask._prefix` | `super()._prefix()` | `"СРОЧНО!"` + `" (повтор)"` |

### 3.3. Полиморфизм

1. **`to_dict()`** — `TaskList.save()` вызывает у каждого элемента; для
   подклассов возвращается расширенный словарь с `kind` и специфичными
   полями. Коллекция не знает конкретных типов.
2. **`Task.from_dict()`** — реестр `kind → класс`:

   ```python
   registry = {"task": Task, "urgent": UrgentTask,
               "regular": RegularTask, "recurring": RecurringTask}
   return registry[kind]._build_from_dict(data)
   ```

   `TaskList.load()` восстанавливает правильный подкласс автоматически.
3. **`_build_from_dict()`** — «виртуальный конструктор»; `RecurringTask`
   переопределяет его, чтобы передать `repeat_every`.
4. **`describe()`** — единый шаблонный метод, разный вывод в зависимости от
   типа (см. 3.1).
5. **`sorted()` / `filter_by_priority()`** — работают с `task.priority` и
   `task.due_date`, которые наследуются всеми подклассами.

### 3.4. `@classmethod`

| Метод | Назначение |
|-------|-----------|
| `Task.from_dict` | публичная полиморфная фабрика из словаря |
| `Task._build_from_dict` | создание экземпляра `cls`; переопределяется в `RecurringTask` |
| `Priority.from_str` | парсинг «3» / «высокий» |
| `Priority.all_levels` | кортеж допустимых уровней |
| `TaskList.load` | загрузка коллекции из JSON |

---

## 4. Описание модулей

### 4.1. `task.py`

**Назначение:** модель задачи + иерархия.

| Элемент | Тип | Что делает |
|---------|-----|-----------|
| `_DATE_RE` | regex | `^\d{4}-\d{2}-\d{2}$` — формат даты |
| `_validate_date(value)` | функция | regex + проверка существования даты в календаре |
| `_validate_description(value)` | функция | тип + `strip()` + запрет пустой строки |
| `Task` | класс | базовая задача: `description`, `due_date`, `priority`, `done` |
| `Task.__init__` | метод | валидирует и сохраняет поля |
| `Task.description` / `.due_date` / `.priority` / `.done` | `@property` + setter | инкапсуляция + валидация |
| `Task._validate_done` | `@staticmethod` | проверка `bool` |
| `Task.from_dict` | `@classmethod` | полиморфная фабрика по `kind` |
| `Task._build_from_dict` | `@classmethod` | создание `cls` из dict |
| `Task.kind` | метод | `"task"`; переопределяется |
| `Task._prefix` | метод-хук | `""`; переопределяется |
| `Task.describe` | метод | Template Method |
| `Task.mark_done` | метод | `self._done = True` |
| `Task.to_dict` | метод | сериализация в dict |
| `Task.__str__` / `__repr__` | dunder | строковое/отладочное представление |
| `UrgentTask` | класс | priority=5, `kind="urgent"`, `_prefix="СРОЧНО!"`, `to_dict+urgent=True` |
| `RegularTask` | класс | priority=3, `kind="regular"`, `_prefix="Обычная:"` |
| `RecurringTask` | класс | наследник `UrgentTask`; `repeat_every`, `kind="recurring"`, `_build_from_dict` |

### 4.2. `priority.py`

**Назначение:** значение приоритета + алгоритмы сортировки/фильтрации/агрегации.

| Элемент | Тип | Что делает |
|---------|-----|-----------|
| `_PRIORITY_LEVELS` | `tuple` | `(1,2,3,4,5)` — неизменяемая константа |
| `_PRIORITY_LABELS` | `tuple[tuple]` | пары `(уровень, метка)` |
| `priority_labels()` | функция | возвращает `_PRIORITY_LABELS` |
| `Priority` | класс | `__slots__=("_value",)`; инкапсуляция + сравнение |
| `Priority._validate` | `@staticmethod` | int/str → int 1..5; отказ от `bool` |
| `Priority._parse_label` | `@staticmethod` | поиск метки через `filter` + лямбда |
| `Priority.value` / `.label` | `@property` | int / текстовая метка (`map` + `dict`) |
| `Priority.from_str` | `@classmethod` | «3» или «высокий» → `Priority` |
| `Priority.all_levels` | `@classmethod` | кортеж уровней |
| `Priority.__int__/__eq__/__hash__/__lt__/__repr__/__str__` | dunder | приведение, сравнение, сортировка |
| `sort_tasks(tasks, by, reverse)` | функция | `sorted(key=lambda ...)`; по приоритету/дате/обоим |
| `filter_by_priority(tasks, level)` | функция | `filter` + лямбда |
| `count_by_priority(tasks)` | функция | `reduce` по словарю счётчиков (неизменяемо) |

### 4.3. `task_list.py`

**Назначение:** коллекция задач + JSON-хранилище.

| Элемент | Тип | Что делает |
|---------|-----|-----------|
| `TaskList` | класс | композиция `list[Task]` |
| `TaskList.__init__(tasks=None)` | метод | принимает `Iterable[Task]` |
| `TaskList.tasks` / `.size` | `@property` | кортеж задач / количество |
| `TaskList.add(*tasks, **kwargs)` | метод | `*args/**kwargs`; `task=` или позиционные |
| `TaskList.remove(index)` | метод | удаление по индексу, возврат задачи |
| `TaskList.remove_by_description(text)` | метод | удаление всех по описанию, возврат количества |
| `TaskList.find(substring)` | метод | `filter` + лямбда (без учёта регистра) |
| `TaskList.find_regex(pattern)` | метод | `re.compile` + `search` |
| `TaskList.complete(index)` | метод | `task.mark_done()` |
| `TaskList.filter(priority, due_date)` | метод | делегирует `filter_by_priority` + дата |
| `TaskList.sorted(by, reverse)` | метод | делегирует `sort_tasks` |
| `TaskList.save(path)` | метод | `json.dump([task.to_dict()...])`, обработка `OSError` |
| `TaskList.load(path)` | `@classmethod` | `json.load` + `Task.from_dict`; `FileNotFoundError`, `JSONDecodeError` |
| `TaskList.__len__/__iter__/__getitem__/__repr__` | dunder | `len`, итерация, `[]`, repr |

### 4.4. `cli.py`

**Назначение:** консольный интерфейс.

| Элемент | Тип | Что делает |
|---------|-----|-----------|
| `log_call` | декоратор | `[log] команда: <name>` |
| `catch_errors` | декоратор | ловит `TypeError, ValueError, KeyError, FileNotFoundError, OSError, IndexError` → код 1 |
| `_DATE_RE` | regex | `^\d{4}-\d{2}-\d{2}$` для CLI-валидации |
| `_validate_cli_date` | `argparse` type | `ArgumentTypeError` при неверном формате |
| `_validate_priority` | `argparse` type | `Priority.from_str` → `ArgumentTypeError` |
| `_load_or_empty(path)` | функция | `TaskList.load` или пустая коллекция |
| `cmd_add/cmd_complete/cmd_remove/cmd_filter/cmd_sort` | обработчики | по одной на команду |
| `build_parser()` | функция | `argparse` с подкомандами |
| `main(argv=None)` | функция | точка входа, возвращает `int` |

### 4.5. `__init__.py`

Экспорт публичного API: `Task`, `UrgentTask`, `RegularTask`, `RecurringTask`,
`TaskList`, `Priority`, `__version__ = "1.0.0"`.

### 4.6. `__main__.py`

```python
from .cli import main
if __name__ == "__main__":
    raise SystemExit(main())
```

Позволяет `python -m todo_pkg ...` без установки. `SystemExit` — встроенное
исключение, **не `sys.exit`**.

---

## 5. Примеры использования

### 5.1. CLI

```bash
todo add "купить хлеб" --due 2026-12-10 --priority 3
todo add "позвонить в банк" --due 2026-12-07 --kind urgent
todo add "оплатить интернет" --due 2026-12-01 --kind recurring --repeat 30
todo complete 0
todo remove --index 1
todo filter --priority 5
todo filter --regex "банк|интернет" --out urgent.txt
todo sort --by priority --stats
todo sort --by date --ascending
todo --file my_tasks.json add "тест" --due 2026-12-31
```

### 5.2. Программный API

```python
from todo_pkg import Task, UrgentTask, RecurringTask, TaskList, Priority

# создание задач
t1 = Task("купить хлеб", "2026-12-10", priority=Priority(3))
t2 = UrgentTask("позвонить в банк", "2026-12-07")          # priority=5
t3 = RecurringTask("оплатить интернет", "2026-12-01", repeat_every=30)

# коллекция
tl = TaskList([t1, t2, t3])
tl.add(Task("полить цветы", "2026-12-08", priority=2))
tl.complete(0)
tl.save("tasks.json")

# загрузка + полиморфное восстановление типов
loaded = TaskList.load("tasks.json")
for task in loaded.sorted(by="priority"):
    print(task.describe())

# фильтрация и регулярки
found = loaded.find_regex(r"банк|интернет")
assert all("банк" in t.description or "интернет" in t.description for t in found)

# статистика через reduce
from todo_pkg.priority import count_by_priority
print(count_by_priority(loaded))   # {1:0, 2:1, 3:1, 4:0, 5:2}
```

### 5.3. JSON-формат

См. README, раздел «JSON-формат файла задач». Ключ `kind` определяет класс
при загрузке: `task` / `urgent` / `regular` / `recurring`.

---

## 6. Таблица «тема семестра → где использована»

| Тема | `task.py` | `priority.py` | `task_list.py` | `cli.py` |
|------|-----------|---------------|----------------|----------|
| **Базовые структуры** (list, tuple, set, str, dict) | `dict` в `to_dict`/`from_dict`; `tuple` в `required`; `str`-валидация | `tuple` константы; `dict` в `count_by_priority`; `str` в `_parse_label` | `list[Task]`; `tuple` в `tasks`; `dict` JSON; `str` | `list` аргументов; `dict` labels |
| **Функции: позиционные/именованные, `*args`/`**kwargs`, рекурсия/итерация** | `from_dict(**kwargs)`-стиль через `data.get`; итерация в `_validate_date` | итерация в `sort_tasks` | `add(*tasks, **kwargs)`; итеративный `for` в `save`/`load` | `wrapper(args, *extra, **kwargs)` в декораторах |
| **Лямбды** | — | `sort_tasks`, `filter_by_priority`, `_parse_label`, `label` | `find`, `find_regex`, `filter` | — |
| **`map`** | — | `label`: `map(lambda pair: ...)` | `[task.to_dict() for task in ...]` (эквивалент) | — |
| **`filter`** | — | `_parse_label`, `filter_by_priority` | `find`, `find_regex` | — |
| **`reduce`** | — | `count_by_priority` | — | — |
| **Декоратор** | — | — | — | `log_call`, `catch_errors` |
| **Неизменяемые преобразования** | `to_dict` возвращает новый dict | `sorted` → новый list; `count_by_priority` — новый dict на каждом шаге; `tuple` константы | `sorted` → новый list; `tasks` → tuple | `result = list(tasks)` — копия |
| **Инкапсуляция** | `_description`, `_due_date`, `_priority`, `_done` | `_value`, `__slots__` | `_tasks` | — |
| **`@property`** | 4 свойства + сеттеры | `value`, `label` | `tasks`, `size` | — |
| **Наследование** | `UrgentTask(Task)`, `RegularTask(Task)`, `RecurringTask(UrgentTask)` | — | — | — |
| **Переопределение** | `kind`, `_prefix`, `to_dict`, `_build_from_dict` | — | — | — |
| **Полиморфизм** | `describe`, `to_dict`, `from_dict` | — | `save` вызывает `task.to_dict()`; `load` — `Task.from_dict` | `args.func(args)` — диспетчеризация по команде |
| **`super()`** | `UrgentTask.__init__/to_dict`, `RegularTask.__init__`, `RecurringTask.__init__/to_dict/_prefix` | — | — | — |
| **`@classmethod`** | `from_dict`, `_build_from_dict` | `from_str`, `all_levels` | `load` | — |
| **Композиция** | `Task ◆── Priority` | — | `TaskList ◆── list[Task]` | `main ◆── TaskList` |
| **`argparse`** | — | — | — | подкоманды, `type`, `choices`, `mutually_exclusive_group`, `set_defaults` |
| **Работа с файлами** | — | — | `open`, `json.dump/load`, `encoding="utf-8"` | `filter --out` (запись), чтение через `TaskList.load` |
| **Регулярные выражения** | `_DATE_RE.search` (валидация даты) | — | `re.compile` + `search` в `find_regex` | `_validate_cli_date`; `re.compile` для `--regex`; `re.error` |
| **Валидация** | `_validate_date`, `_validate_description`, `_validate_done`, сеттеры | `_validate` (1..5, отказ от `bool`), `_parse_label`, `from_str` | индексы, строки, пути, структура JSON, существование файла | `argparse` `type`, `choices`, `mutually_exclusive_group`, `_validate_cli_date`, `_validate_priority` |
| **Обработка ошибок** | `TypeError`/`ValueError` с сообщениями | `TypeError`/`ValueError` | `OSError`, `JSONDecodeError`, `FileNotFoundError`, `IndexError` | `@catch_errors` (6 типов исключений) → код 1; argparse → код 2 |

---

## 7. Обработка ошибок: сводка

| Ситуация | Где ловится | Результат |
|----------|-------------|-----------|
| Неверная дата `2026-13-40` | `_validate_date` | `ValueError` → `@catch_errors` → `[ошибка] ...`, код 1 |
| Пустое описание | `_validate_description` | `ValueError` → код 1 |
| Приоритет 7 | `Priority._validate` | `ValueError` → `ArgumentTypeError` (argparse) или код 1 |
| Неверный индекс `complete 99` | `TaskList.complete` | `IndexError` → код 1 |
| Нет файла при `filter` | `_load_or_empty` | пустая коллекция (не ошибка) |
| Битый JSON | `TaskList.load` | `ValueError` → `[ошибка] некорректный JSON ...`, код 1 |
| Нет прав на запись | `TaskList.save` | `OSError` → код 1 |
| Неверный regex `--regex "["` | `cmd_filter` | `ValueError` → код 1 |
| Неверные аргументы CLI | `argparse` | код 2 (стандартное поведение) |

---

## 8. Требования и их выполнение

| Требование | Где выполнено |
|-----------|---------------|
| Ровно 3 модуля + CLI-точка входа | `task.py`, `task_list.py`, `priority.py` + `cli.py`/`__main__.py` |
| Классы с инкапсуляцией | `Task`, `Priority`, `TaskList` |
| Наследование + переопределение + `super()` | `UrgentTask`, `RegularTask`, `RecurringTask` |
| Функции И классы в модулях | функции `_validate_*`, `sort_tasks`, `filter_by_priority`, `count_by_priority`, `priority_labels` |
| Все 5 функций | `add`, `complete`, `remove`, `filter`, `sort` — подкоманды CLI |
| `pip install` в venv | `pyproject.toml` (PEP 517/621), `[project.scripts]` |
| Готов к GitHub | `README.md`, `DOCS.md`, `RUN.md`, `LICENSE`, `.gitignore` (рекомендуется) |
| Semver 1.0.0 | `pyproject.toml`, `__init__.py` |
| JSON + обработка ошибок | `TaskList.save/load`, `_load_or_empty`, `@catch_errors` |
| Docstring с Args/Return/Raises | каждый класс/функция/метод |
| `sys` не используется | подтверждено (см. §9) |

---

## 9. Подтверждение: `sys` не используется

Поиск по всем модулям не находит `import sys`, `sys.argv`, `sys.exit`,
`sys.stdout`, `sys.stderr`, `sys.path`:

- аргументы CLI — только `argparse` (`parse_args(argv)`; `argv=None` —
  argparse сам берёт аргументы процесса);
- завершение — `raise SystemExit(main())` в `__main__.py` (**встроенное
  исключение**, не модуль `sys`);
- вывод — `print()` и `open(..., "w")`;
- коды возврата — `return int` из `main()`.

---

## 10. Расширение

- **Новый тип задачи:** добавить класс-наследник `Task`, переопределить
  `kind()`/`_prefix()`/`to_dict()`/`_build_from_dict()`, зарегистрировать
  в `registry` внутри `Task.from_dict` и в `choices` подкоманды `add`.
- **Новый фильтр:** добавить аргумент в `p_filter` и ветку в `cmd_filter`.
- **Новое хранилище (SQLite/CSV):** создать подкласс `TaskList` с
  переопределёнными `save`/`load` — остальной код не меняется (полиморфизм).
- **Тесты:** добавить `tests/` и `pytest` (см. `pyproject.toml`,
  `[tool.pytest.ini_options]`).
