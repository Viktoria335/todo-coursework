"""
Модуль priority.py — управление приоритетами и сортировка задач.

Содержит:
    - Priority       — класс-обёртка над целочисленным приоритетом 1..5
                       с инкапсуляцией, @property, сравнением, @classmethod-парсером.
    - sort_tasks     — сортировка списка задач по приоритету и/или дате
                       (лямбды + sorted(key=...)).
    - filter_by_priority — фильтрация задач по приоритету (filter + лямбда).
    - count_by_priority  — агрегация через reduce (подсчёт задач по приоритетам).
    - priority_labels    — неизменяемое отображение (tuple) меток приоритетов.

Используемые темы семестра:
    - базовые структуры (tuple, dict, str)
    - инкапсуляция и @property
    - @classmethod (from_str, all_levels)
    - функциональное программирование: лямбды, map, filter, reduce, sorted(key=...)
    - неизменяемые преобразования (tuple вместо list для констант)
    - валидация
"""

from functools import reduce
from typing import Iterable, List
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .task import Task


# Неизменяемый кортеж допустимых уровней приоритета (1 — самый низкий, 5 — самый высокий).
_PRIORITY_LEVELS = (1, 2, 3, 4, 5)

# Неизменяемое отображение уровень -> текстовая метка.
# Используется map/tuple при формировании, а не изменяется после создания.
_PRIORITY_LABELS = (
    (1, "очень низкий"),
    (2, "низкий"),
    (3, "средний"),
    (4, "высокий"),
    (5, "критический"),
)


def priority_labels() -> tuple:
    """
    Что делает?
        Возвращает неизменяемый кортеж пар (уровень, метка) для всех приоритетов.

    Args:
        Не принимает.

    Return:
        tuple: кортеж пар (int, str) — (1, "очень низкий") ... (5, "критический").

    Raises:
        Не вызывает.
    """
    return _PRIORITY_LABELS


class Priority:
    """
    Что делает?
        Инкапсулирует целочисленный приоритет задачи в диапазоне 1..5.
        Поддерживает сравнение, приведение к int, строковое представление,
        парсинг из строки через @classmethod.

    Args:
        value (int | str): уровень приоритета 1..5 или его текстовая метка.

    Return:
        Не возвращает (конструктор).

    Raises:
        TypeError: если value не int и не str.
        ValueError: если уровень вне 1..5 или метка неизвестна.
    """

    __slots__ = ("_value",)

    def __init__(self, value):
        self._value = self._validate(value)

    # ---------- валидация ----------

    @staticmethod
    def _validate(value) -> int:
        """
        Что делает?
            Приводит значение к int и проверяет, что оно в диапазоне 1..5.

        Args:
            value (int | str): уровень или метка приоритета.

        Return:
            int: валидный уровень приоритета.

        Raises:
            TypeError: если value не int и не str.
            ValueError: если уровень вне 1..5 или метка неизвестна.
        """
        if isinstance(value, bool):
            # bool — подкласс int, но приоритетом быть не должен.
            raise TypeError("Приоритет не может быть bool.")
        if isinstance(value, int):
            level = value
        elif isinstance(value, str):
            level = Priority._parse_label(value)
        else:
            raise TypeError("Приоритет должен быть int или str.")
        if level not in _PRIORITY_LEVELS:
            raise ValueError(f"Приоритет должен быть в диапазоне 1..5, получено: {level}.")
        return level

    @staticmethod
    def _parse_label(text: str) -> int:
        """
        Что делает?
            Ищет числовой уровень по текстовой метке (без учёта регистра)
            с помощью filter + лямбда.

        Args:
            text (str): метка, например "высокий".

        Return:
            int: найденный уровень 1..5.

        Raises:
            ValueError: если метка не найдена.
        """
        normalized = text.strip().lower()
        matches = tuple(
            filter(lambda pair: pair[1] == normalized, _PRIORITY_LABELS)
        )
        if not matches:
            raise ValueError(f"Неизвестная метка приоритета: '{text}'.")
        return matches[0][0]

    # ---------- @property ----------

    @property
    def value(self) -> int:
        """
        Что делает?
            Возвращает числовой уровень приоритета.

        Args:
            Не принимает.

        Return:
            int: уровень 1..5.

        Raises:
            Не вызывает.
        """
        return self._value

    @property
    def label(self) -> str:
        """
        Что делает?
            Возвращает текстовую метку приоритета.

        Args:
            Не принимает.

        Return:
            str: метка, например "высокий".

        Raises:
            Не вызывает.
        """
        # map + dict для поиска метки по уровню.
        pairs = map(lambda pair: (pair[0], pair[1]), _PRIORITY_LABELS)
        mapping = dict(pairs)
        return mapping[self._value]

    # ---------- @classmethod ----------

    @classmethod
    def from_str(cls, text: str) -> "Priority":
        """
        Что делает?
            Создаёт Priority из строки: либо числа "3", либо метки "высокий".

        Args:
            text (str): строка-представление приоритета.

        Return:
            Priority: новый экземпляр.

        Raises:
            TypeError: если text не строка.
            ValueError: если строку не удалось распарсить.
        """
        if not isinstance(text, str):
            raise TypeError("from_str ожидает строку.")
        stripped = text.strip()
        if stripped.isdigit():
            return cls(int(stripped))
        return cls(stripped)

    @classmethod
    def all_levels(cls) -> tuple:
        """
        Что делает?
            Возвращает кортеж всех допустимых числовых уровней.

        Args:
            Не принимает.

        Return:
            tuple: (1, 2, 3, 4, 5).

        Raises:
            Не вызывает.
        """
        return _PRIORITY_LEVELS

    # ---------- сравнение и приведение ----------

    def __int__(self) -> int:
        """
        Что делает?
            Приводит Priority к int.

        Args:
            Не принимает.

        Return:
            int: уровень приоритета.

        Raises:
            Не вызывает.
        """
        return self._value

    def __eq__(self, other) -> bool:
        """
        Что делает?
            Сравнивает Priority с Priority или int по числовому значению.

        Args:
            other (Priority | int): объект сравнения.

        Return:
            bool: True, если значения равны.

        Raises:
            Не вызывает (возвращает False при несравнимых типах).
        """
        if isinstance(other, Priority):
            return self._value == other._value
        if isinstance(other, int) and not isinstance(other, bool):
            return self._value == other
        return NotImplemented

    def __hash__(self) -> int:
        """
        Что делает?
            Хеш по числовому значению (для использования в set/dict).

        Args:
            Не принимает.

        Return:
            int: хеш.

        Raises:
            Не вызывает.
        """
        return hash(self._value)

    def __lt__(self, other) -> bool:
        """
        Что делает?
            Сравнение «меньше» — для сортировки по возрастанию приоритета.

        Args:
            other (Priority | int): объект сравнения.

        Return:
            bool: True, если self < other.

        Raises:
            TypeError: если other несравним.
        """
        return self._value < int(other)

    def __repr__(self) -> str:
        """
        Что делает?
            Отладочное представление.

        Args:
            Не принимает.

        Return:
            str: repr-строка.

        Raises:
            Не вызывает.
        """
        return f"Priority({self._value})"

    def __str__(self) -> str:
        """
        Что делает?
            Строковое представление: "3 (средний)".

        Args:
            Не принимает.

        Return:
            str: строка вида "<уровень> (<метка>)".

        Raises:
            Не вызывает.
        """
        return f"{self._value} ({self.label})"


# ---------- функции работы со списком задач ----------

def sort_tasks(tasks: Iterable["Task"], by: str = "priority", reverse: bool = True) -> List["Task"]:
    """
    Что делает?
        Сортирует задачи по приоритету и/или дате.
        По умолчанию — по приоритету по убыванию (важные сверху),
        при равенстве приоритета — по дате по возрастанию.

    Args:
        tasks (Iterable[Task]): исходные задачи.
        by (str, optional): "priority" | "date" | "both". По умолчанию "priority".
        reverse (bool, optional): True — по убыванию приоритета. По умолчанию True.

    Return:
        List[Task]: новый отсортированный список (исходный не меняется).

    Raises:
        ValueError: если by не из {"priority", "date", "both"}.
    """
    tasks_list = list(tasks)
    if by == "priority":
        key = lambda task: (int(task.priority), task.due_date)
    elif by == "date":
        key = lambda task: (task.due_date, int(task.priority))
    elif by == "both":
        key = lambda task: (int(task.priority), task.due_date)
    else:
        raise ValueError(f"Неизвестный параметр сортировки: '{by}'.")
    # sorted возвращает новый список — неизменяемое преобразование.
    return sorted(tasks_list, key=key, reverse=reverse)


def filter_by_priority(tasks: Iterable["Task"], level) -> List["Task"]:
    """
    Что делает?
        Оставляет только задачи с указанным приоритетом (filter + лямбда).

    Args:
        tasks (Iterable[Task]): исходные задачи.
        level (Priority | int | str): целевой приоритет.

    Return:
        List[Task]: отфильтрованный список.

    Raises:
        TypeError/ValueError: если level не удаётся привести к Priority.
    """
    target = level if isinstance(level, Priority) else Priority.from_str(level) if isinstance(level, str) else Priority(level)
    return list(filter(lambda task: int(task.priority) == int(target), tasks))


def count_by_priority(tasks: Iterable["Task"]) -> dict:
    """
    Что делает?
        Считает количество задач по каждому приоритету (reduce).
        Использует reduce для агрегации словаря {уровень: количество}.

    Args:
        tasks (Iterable[Task]): исходные задачи.

    Return:
        dict: словарь {int_уровень: int_количество} для всех уровней 1..5.

    Raises:
        Не вызывает.
    """
    initial = {level: 0 for level in _PRIORITY_LEVELS}

    def _accumulate(acc: dict, task: "Task") -> dict:
        """
        Что делает?
            Увеличивает счётчик приоритета задачи на 1 (неизменяемо — новый dict).

        Args:
            acc (dict): аккумулятор.
            task (Task): очередная задача.

        Return:
            dict: новый аккумулятор.

        Raises:
            Не вызывает.
        """
        level = int(task.priority)
        new_acc = dict(acc)
        new_acc[level] = new_acc.get(level, 0) + 1
        return new_acc

    return reduce(_accumulate, list(tasks), initial)
