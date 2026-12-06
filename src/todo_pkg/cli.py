"""
Модуль cli.py — консольный интерфейс пакета todo_pkg.

Содержит:
    - декоратор @log_call          — логирование вызовов CLI-команд.
    - декоратор @catch_errors     — единая обработка ошибок (возврат кода).
    - функции-обработчики команд  — cmd_add, cmd_complete, cmd_remove,
                                    cmd_filter, cmd_sort.
    - build_parser()              — сборка argparse-парсера с подкомандами.
    - main()                      — точка входа.

Используемые темы семестра:
    - argparse (подкоманды, типы, required, choices, metavar)
    - регулярные выражения (валидация --due и --regex)
    - декораторы (логирование + перехват ошибок)
    - работа с файлами (JSON через TaskList)
    - обработка ошибок (try/except, SystemExit с кодами)
    - функции: *args/**kwargs в декораторах
"""

import argparse
import re
from functools import wraps

from .task import Task, UrgentTask, RegularTask, RecurringTask
from .task_list import TaskList
from .priority import Priority, count_by_priority, priority_labels


# ---------- декораторы ----------

def log_call(func):
    """
    Что делает?
        Декоратор: печатает имя вызванной команды и её аргументы перед вызовом.
        Демонстрирует тему декораторов и *args/**kwargs.

    Args:
        func (callable): оборачиваемая функция.

    Return:
        callable: обёртка с логированием.

    Raises:
        Не вызывает.
    """
    @wraps(func)
    def wrapper(args, *extra, **kwargs):
        """
        Что делает?
            Обёртка: логирует вызов и вызывает исходную функцию.

        Args:
            args (argparse.Namespace): разобранные аргументы CLI.
            *extra: дополнительные позиционные аргументы.
            **kwargs: дополнительные именованные аргументы.

        Return:
            int: код возврата исходной функции.

        Raises:
            Пробрасывает исключения исходной функции.
        """
        command = getattr(args, "command", "unknown")
        print(f"[log] команда: {command}")
        return func(args, *extra, **kwargs)
    return wrapper


def catch_errors(func):
    """
    Что делает?
        Декоратор: перехватывает ожидаемые ошибки (TypeError, ValueError,
        KeyError, FileNotFoundError, OSError, IndexError), печатает сообщение
        и возвращает код 1. Успех — код 0.

    Args:
        func (callable): оборачиваемая функция.

    Return:
        callable: обёртка с обработкой ошибок.

    Raises:
        Не вызывает (все ожидаемые исключения перехватываются).
    """
    @wraps(func)
    def wrapper(args, *extra, **kwargs):
        """
        Что делает?
            Обёртка: выполняет функцию, ловит ожидаемые исключения.

        Args:
            args (argparse.Namespace): аргументы CLI.
            *extra: дополнительные позиционные аргументы.
            **kwargs: дополнительные именованные аргументы.

        Return:
            int: 0 при успехе, 1 при ожидаемой ошибке.

        Raises:
            Не вызывает.
        """
        try:
            return func(args, *extra, **kwargs)
        except (TypeError, ValueError, KeyError, FileNotFoundError,
                OSError, IndexError) as exc:
            print(f"[ошибка] {exc}")
            return 1
    return wrapper


# ---------- регулярки для CLI-валидации ----------

_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _validate_cli_date(value: str) -> str:
    """
    Что делает?
        Валидирует дату из CLI через регулярное выражение (формат YYYY-MM-DD).

    Args:
        value (str): строка даты.

    Return:
        str: та же строка, если формат верный.

    Raises:
        argparse.ArgumentTypeError: если формат неверный.
    """
    if not _DATE_RE.search(value):
        raise argparse.ArgumentTypeError(
            f"дата '{value}' не соответствует формату YYYY-MM-DD"
        )
    return value


def _validate_priority(value: str) -> Priority:
    """
    Что делает?
        Приводит строку CLI к Priority (число 1..5 или метка).

    Args:
        value (str): значение из CLI.

    Return:
        Priority: валидный приоритет.

    Raises:
        argparse.ArgumentTypeError: если распарсить не удалось.
    """
    try:
        return Priority.from_str(value)
    except (TypeError, ValueError) as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


# ---------- загрузка / сохранение ----------

def _load_or_empty(path: str) -> TaskList:
    """
    Что делает?
        Загружает TaskList из файла; если файла нет — возвращает пустой.

    Args:
        path (str): путь к JSON-файлу.

    Return:
        TaskList: загруженная или пустая коллекция.

    Raises:
        ValueError/OSError: если файл есть, но битый/недоступный.
    """
    try:
        return TaskList.load(path)
    except FileNotFoundError:
        return TaskList()


# ---------- обработчики команд ----------

@catch_errors
@log_call
def cmd_add(args) -> int:
    """
    Что делает?
        Добавляет задачу выбранного типа в файл.

    Args:
        args (argparse.Namespace): поля description, due, priority, kind, repeat, file.

    Return:
        int: код возврата (0 — успех).

    Raises:
        TypeError/ValueError/OSError: при неверных данных (перехватываются декоратором).
    """
    tasks = _load_or_empty(args.file)
    if args.kind == "urgent":
        task = UrgentTask(args.description, args.due, priority=args.priority)
    elif args.kind == "regular":
        task = RegularTask(args.description, args.due, priority=args.priority)
    elif args.kind == "recurring":
        task = RecurringTask(args.description, args.due,
                             repeat_every=args.repeat, priority=args.priority)
    else:
        task = Task(args.description, args.due, priority=args.priority)
    tasks.add(task)
    tasks.save(args.file)
    print(f"[ok] добавлено: {task.describe()}")
    print(f"[ok] всего задач: {tasks.size} -> {args.file}")
    return 0


@catch_errors
@log_call
def cmd_complete(args) -> int:
    """
    Что делает?
        Отмечает задачу по индексу выполненной и сохраняет файл.

    Args:
        args (argparse.Namespace): поля index, file.

    Return:
        int: код возврата (0 — успех).

    Raises:
        IndexError/OSError: при неверном индексе/файле (перехватываются).
    """
    tasks = _load_or_empty(args.file)
    task = tasks.complete(args.index)
    tasks.save(args.file)
    print(f"[ok] выполнено: {task.describe()}")
    return 0


@catch_errors
@log_call
def cmd_remove(args) -> int:
    """
    Что делает?
        Удаляет задачу по индексу или по описанию.

    Args:
        args (argparse.Namespace): поля index, description, file.

    Return:
        int: код возврата (0 — успех).

    Raises:
        TypeError/ValueError/IndexError/OSError: при неверных данных.
    """
    tasks = _load_or_empty(args.file)
    if args.description is not None:
        removed = tasks.remove_by_description(args.description)
        if removed == 0:
            print(f"[!] задач с описанием '{args.description}' не найдено")
            return 1
        print(f"[ok] удалено по описанию: {removed}")
    else:
        task = tasks.remove(args.index)
        print(f"[ok] удалено: {task.describe()}")
    tasks.save(args.file)
    return 0


@catch_errors
@log_call
def cmd_filter(args) -> int:
    """
    Что делает?
        Фильтрует задачи по приоритету, дате и/или регулярному выражению.
        Результат печатает в терминал или в файл (--out).

    Args:
        args (argparse.Namespace): поля priority, date, regex, out, file.

    Return:
        int: код возврата (0 — успех).

    Raises:
        ValueError/OSError: при неверных данных.
    """
    tasks = _load_or_empty(args.file)
    result = list(tasks)
    if args.priority is not None:
        result = [t for t in result if int(t.priority) == int(args.priority)]
    if args.date is not None:
        result = [t for t in result if t.due_date == args.date]
    if args.regex is not None:
        try:
            compiled = re.compile(args.regex)
        except re.error as exc:
            raise ValueError(f"некорректное регулярное выражение: {exc}") from exc
        result = [t for t in result if compiled.search(t.description)]

    lines = [t.describe() for t in result] or ["(нет задач)"]
    if args.out:
        with open(args.out, "w", encoding="utf-8") as fh:
            fh.write("\n".join(lines) + "\n")
        print(f"[ok] записано {len(result)} задач в '{args.out}'")
    else:
        for line in lines:
            print(line)
        print(f"[ok] найдено: {len(result)}")
    return 0


@catch_errors
@log_call
def cmd_sort(args) -> int:
    """
    Что делает?
        Сортирует задачи по приоритету/дате и печатает результат.

    Args:
        args (argparse.Namespace): поля by, reverse, stats, file.

    Return:
        int: код возврата (0 — успех).

    Raises:
        ValueError/OSError: при неверных данных.
    """
    tasks = _load_or_empty(args.file)
    ordered = tasks.sorted(by=args.by, reverse=not args.ascending)
    for line in (t.describe() for t in ordered):
        print(line)
    if args.stats:
        stats = count_by_priority(ordered)
        labels = dict(priority_labels())
        print("[stats] по приоритетам:")
        for level in sorted(stats):
            print(f"  {level} ({labels[level]}): {stats[level]}")
    return 0


# ---------- сборка парсера ----------

def build_parser() -> argparse.ArgumentParser:
    """
    Что делает?
        Собирает argparse-парсер с пятью подкомандами.

    Args:
        Не принимает.

    Return:
        argparse.ArgumentParser: готовый парсер.

    Raises:
        Не вызывает.
    """
    parser = argparse.ArgumentParser(
        prog="todo",
        description="Управление задачами (to-do list) — курсовая работа.",
    )
    parser.add_argument("--file", default="tasks.json",
                        help="путь к JSON-файлу задач (по умолчанию tasks.json)")
    sub = parser.add_subparsers(dest="command", required=True)

    # add
    p_add = sub.add_parser("add", help="добавить задачу")
    p_add.add_argument("description", help="описание задачи")
    p_add.add_argument("--due", required=True, type=_validate_cli_date,
                       help="дата YYYY-MM-DD")
    p_add.add_argument("--priority", type=_validate_priority, default=Priority(3),
                       help="приоритет 1..5 или метка")
    p_add.add_argument("--kind", choices=("task", "urgent", "regular", "recurring"),
                       default="task", help="тип задачи")
    p_add.add_argument("--repeat", type=int, default=1,
                       help="период повтора (для --kind recurring)")
    p_add.set_defaults(func=cmd_add)

    # complete
    p_done = sub.add_parser("complete", help="отметить задачу выполненной")
    p_done.add_argument("index", type=int, help="индекс задачи (0-based)")
    p_done.set_defaults(func=cmd_complete)

    # remove
    p_rm = sub.add_parser("remove", help="удалить задачу по индексу или описанию")
    group = p_rm.add_mutually_exclusive_group(required=True)
    group.add_argument("--index", type=int, help="индекс задачи")
    group.add_argument("--description", help="описание задачи")
    p_rm.set_defaults(func=cmd_remove)

    # filter
    p_filter = sub.add_parser("filter", help="фильтрация по приоритету/дате/regex")
    p_filter.add_argument("--priority", type=_validate_priority, default=None)
    p_filter.add_argument("--date", type=_validate_cli_date, default=None)
    p_filter.add_argument("--regex", default=None, help="регулярное выражение")
    p_filter.add_argument("--out", default=None, help="файл для вывода")
    p_filter.set_defaults(func=cmd_filter)

    # sort
    p_sort = sub.add_parser("sort", help="сортировка задач")
    p_sort.add_argument("--by", choices=("priority", "date", "both"),
                        default="priority")
    p_sort.add_argument("--ascending", action="store_true",
                        help="по возрастанию (по умолчанию — по убыванию)")
    p_sort.add_argument("--stats", action="store_true",
                        help="показать статистику по приоритетам")
    p_sort.set_defaults(func=cmd_sort)

    return parser


def main(argv=None) -> int:
    """
    Что делает?
        Точка входа CLI: парсит аргументы и вызывает обработчик команды.
        Возвращает код; обёртка __main__ превращает его в SystemExit(code).

    Args:
        argv (list[str] | None): аргументы; None — брать из argparse (os-level).

    Return:
        int: код возврата (0 — успех, 1 — ошибка).

    Raises:
        Не вызывает (ожидаемые ошибки перехвачены декоратором).
    """
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)
