"""
Модуль task.py — модель задачи и иерархия классов задач.

Содержит:
    - Task          — базовая задача (шаблонный метод describe + хук _prefix).
    - UrgentTask    — срочная задача (наследник Task, priority=5 по умолчанию).
    - RegularTask   — обычная задача (наследник Task, priority=3 по умолчанию).
    - RecurringTask — повторяющаяся срочная задача (наследник UrgentTask,
                      демонстрирует цепочку super() через два уровня).

Используемые темы семестра:
    - инкапсуляция (_description, _done, _due_date, _priority)
    - @property + валидация
    - @classmethod (from_dict)
    - наследование, переопределение методов, super()
    - полиморфизм (describe/kind/to_dict переопределены)
    - базовые структуры (str, dict, tuple)
    - регулярные выражения (валидация даты YYYY-MM-DD)
"""

import re
from datetime import date
from .priority import Priority


_DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _validate_date(value: str) -> str:
    """
    Что делает?
        Проверяет строку даты формата YYYY-MM-DD регулярным выражением
        и существование даты в календаре.

    Args:
        value (str): строка даты.

    Return:
        str: нормализованная дата.

    Raises:
        TypeError: если value не строка.
        ValueError: если формат или дата неверны.
    """
    if not isinstance(value, str):
        raise TypeError("Дата должна быть строкой формата YYYY-MM-DD.")
    if not _DATE_RE.search(value):
        raise ValueError(f"Дата '{value}' не соответствует формату YYYY-MM-DD.")
    try:
        y, m, d = (int(part) for part in value.split("-"))
        date(y, m, d)
    except ValueError as exc:
        raise ValueError(f"Дата '{value}' не существует: {exc}") from exc
    return value


def _validate_description(value: str) -> str:
    """
    Что делает?
        Проверяет описание: непустая строка без ведущих/хвостовых пробелов.

    Args:
        value (str): описание.

    Return:
        str: очищенное описание.

    Raises:
        TypeError: если value не строка.
        ValueError: если после strip() пусто.
    """
    if not isinstance(value, str):
        raise TypeError("Описание должно быть строкой.")
    cleaned = value.strip()
    if not cleaned:
        raise ValueError("Описание не может быть пустым.")
    return cleaned


class Task:
    """
    Что делает?
        Базовая модель задачи с инкапсуляцией и шаблонным методом describe().
        Подклассы переопределяют _prefix() и kind(), а describe() остаётся
        единым для всей иерархии (Template Method + super()).

    Args:
        description (str): описание задачи.
        due_date (str): дата YYYY-MM-DD.
        priority (Priority | int): приоритет 1..5.
        done (bool, optional): статус. По умолчанию False.

    Return:
        Не возвращает (конструктор).

    Raises:
        TypeError/ValueError: при неверных типах/значениях.
    """

    def __init__(self, description: str, due_date: str, priority, done: bool = False):
        self._description = _validate_description(description)
        self._due_date = _validate_date(due_date)
        self._priority = priority if isinstance(priority, Priority) else Priority(priority)
        self._done = self._validate_done(done)

    # ---------- @property ----------

    @property
    def description(self) -> str:
        """
        Что делает?
            Возвращает описание.

        Args:
            Не принимает.

        Return:
            str: описание.

        Raises:
            Не вызывает.
        """
        return self._description

    @description.setter
    def description(self, value: str) -> None:
        """
        Что делает?
            Устанавливает описание с валидацией.

        Args:
            value (str): новое описание.

        Return:
            Не возвращает.

        Raises:
            TypeError/ValueError: при неверных значениях.
        """
        self._description = _validate_description(value)

    @property
    def due_date(self) -> str:
        """
        Что делает?
            Возвращает дату задачи.

        Args:
            Не принимает.

        Return:
            str: дата YYYY-MM-DD.

        Raises:
            Не вызывает.
        """
        return self._due_date

    @due_date.setter
    def due_date(self, value: str) -> None:
        """
        Что делает?
            Устанавливает дату с валидацией.

        Args:
            value (str): дата YYYY-MM-DD.

        Return:
            Не возвращает.

        Raises:
            TypeError/ValueError: при неверных значениях.
        """
        self._due_date = _validate_date(value)

    @property
    def priority(self) -> Priority:
        """
        Что делает?
            Возвращает приоритет.

        Args:
            Не принимает.

        Return:
            Priority: приоритет.

        Raises:
            Не вызывает.
        """
        return self._priority

    @priority.setter
    def priority(self, value) -> None:
        """
        Что делает?
            Устанавливает приоритет с приведением к Priority.

        Args:
            value (Priority | int): новый приоритет.

        Return:
            Не возвращает.

        Raises:
            TypeError/ValueError: при неверных значениях.
        """
        self._priority = value if isinstance(value, Priority) else Priority(value)

    @property
    def done(self) -> bool:
        """
        Что делает?
            Возвращает статус выполнения.

        Args:
            Не принимает.

        Return:
            bool: статус.

        Raises:
            Не вызывает.
        """
        return self._done

    @done.setter
    def done(self, value: bool) -> None:
        """
        Что делает?
            Устанавливает статус с валидацией типа.

        Args:
            value (bool): новый статус.

        Return:
            Не возвращает.

        Raises:
            TypeError: если value не bool.
        """
        self._done = self._validate_done(value)

    # ---------- валидация ----------

    @staticmethod
    def _validate_done(value: bool) -> bool:
        """
        Что делает?
            Проверяет, что статус — bool.

        Args:
            value (bool): значение.

        Return:
            bool: значение.

        Raises:
            TypeError: если не bool.
        """
        if not isinstance(value, bool):
            raise TypeError("Статус 'done' должен быть bool.")
        return value

    # ---------- @classmethod-фабрика (полиморфное восстановление) ----------

    @classmethod
    def from_dict(cls, data: dict) -> "Task":
        """
        Что делает?
            Полиморфная фабрика: по полю 'kind' восстанавливает нужный подкласс.
            Если kind отсутствует — создаёт базовый Task.

        Args:
            data (dict): словарь с полями description, due_date, priority, done, kind.

        Return:
            Task: экземпляр Task или подкласса.

        Raises:
            KeyError: если нет обязательных ключей.
            ValueError: если kind неизвестен.
            TypeError: если data не dict.
        """
        if not isinstance(data, dict):
            raise TypeError("from_dict ожидает dict.")
        for key in ("description", "due_date", "priority"):
            if key not in data:
                raise KeyError(f"В словаре отсутствует ключ '{key}'.")
        kind = data.get("kind", "task")
        registry = {
            "task": Task,
            "urgent": UrgentTask,
            "regular": RegularTask,
            "recurring": RecurringTask,
        }
        if kind not in registry:
            raise ValueError(f"Неизвестный тип задачи: '{kind}'.")
        target_cls = registry[kind]
        # Если это сам Task (kind="task") — вызываем cls, чтобы поддержать
        # вызов подкласса через cls.from_dict без kind. Иначе — нужный подкласс.
        return target_cls._build_from_dict(data)

    @classmethod
    def _build_from_dict(cls, data: dict) -> "Task":
        """
        Что делает?
            Создаёт экземпляр текущего класса из словаря.
            Переопределяется только при необходимости (в текущей иерархии не нужно).

        Args:
            data (dict): словарь с полями задачи.

        Return:
            Task: новый экземпляр cls.

        Raises:
            TypeError/ValueError: при неверных значениях.
        """
        return cls(
            description=data["description"],
            due_date=data["due_date"],
            priority=data["priority"],
            done=data.get("done", False),
        )

    # ---------- шаблонный метод и хуки ----------

    def kind(self) -> str:
        """
        Что делает?
            Возвращает строковый идентификатор типа задачи.
            Переопределяется в каждом подклассе.

        Args:
            Не принимает.

        Return:
            str: "task" для базового класса.

        Raises:
            Не вызывает.
        """
        return "task"

    def _prefix(self) -> str:
        """
        Что делает?
            Хук: возвращает префикс для describe(). Переопределяется подклассами.

        Args:
            Не принимает.

        Return:
            str: пустая строка для базового класса.

        Raises:
            Не вызывает.
        """
        return ""

    def describe(self) -> str:
        """
        Что делает?
            Шаблонный метод: собирает описание из префикса (хук _prefix),
            статуса, описания, даты и приоритета. Подклассы меняют только
            _prefix(), не дублируя тело describe().

        Args:
            Не принимает.

        Return:
            str: человекочитаемое описание.

        Raises:
            Не вызывает.
        """
        mark = "[x]" if self._done else "[ ]"
        prefix = self._prefix()
        head = f"{prefix} " if prefix else ""
        return (
            f"{head}{mark} {self._description} "
            f"(до {self._due_date}, приоритет {int(self._priority)})"
        )

    def mark_done(self) -> None:
        """
        Что делает?
            Отмечает задачу выполненной.

        Args:
            Не принимает.

        Return:
            Не возвращает.

        Raises:
            Не вызывает.
        """
        self._done = True

    def to_dict(self) -> dict:
        """
        Что делает?
            Сериализует задачу в словарь. Переопределяется подклассами
            (добавляют поле kind и/или специфичные поля через super()).

        Args:
            Не принимает.

        Return:
            dict: словарь с полями задачи.

        Raises:
            Не вызывает.
        """
        return {
            "kind": self.kind(),
            "description": self._description,
            "due_date": self._due_date,
            "priority": int(self._priority),
            "done": self._done,
        }

    # ---------- dunder ----------

    def __str__(self) -> str:
        """
        Что делает?
            Строковое представление (делегирует describe).

        Args:
            Не принимает.

        Return:
            str: описание.

        Raises:
            Не вызывает.
        """
        return self.describe()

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
        return (
            f"{type(self).__name__}(description={self._description!r}, "
            f"due_date={self._due_date!r}, priority={int(self._priority)}, done={self._done})"
        )


class UrgentTask(Task):
    """
    Что делает?
        Срочная задача. Переопределяет kind(), _prefix() и to_dict();
        в to_dict() вызывает super() и добавляет поле urgent=True.

    Args:
        description (str): описание.
        due_date (str): дата YYYY-MM-DD.
        priority (Priority | int, optional): приоритет. По умолчанию 5.
        done (bool, optional): статус. По умолчанию False.

    Return:
        Не возвращает (конструктор).

    Raises:
        TypeError/ValueError: при неверных значениях.
    """

    def __init__(self, description: str, due_date: str, priority=5, done: bool = False):
        super().__init__(description, due_date, priority, done)

    def kind(self) -> str:
        """
        Что делает?
            Идентификатор типа: "urgent".

        Args:
            Не принимает.

        Return:
            str: "urgent".

        Raises:
            Не вызывает.
        """
        return "urgent"

    def _prefix(self) -> str:
        """
        Что делает?
            Префикс описания: «СРОЧНО!».

        Args:
            Не принимает.

        Return:
            str: "СРОЧНО!".

        Raises:
            Не вызывает.
        """
        return "СРОЧНО!"

    def to_dict(self) -> dict:
        """
        Что делает?
            Сериализует срочную задачу; через super() получает базовый dict
            и добавляет флаг urgent=True.

        Args:
            Не принимает.

        Return:
            dict: словарь с полями задачи + urgent=True.

        Raises:
            Не вызывает.
        """
        data = super().to_dict()
        data["urgent"] = True
        return data


class RegularTask(Task):
    """
    Что делает?
        Обычная задача. Переопределяет kind() и _prefix().

    Args:
        description (str): описание.
        due_date (str): дата YYYY-MM-DD.
        priority (Priority | int, optional): приоритет. По умолчанию 3.
        done (bool, optional): статус. По умолчанию False.

    Return:
        Не возвращает (конструктор).

    Raises:
        TypeError/ValueError: при неверных значениях.
    """

    def __init__(self, description: str, due_date: str, priority=3, done: bool = False):
        super().__init__(description, due_date, priority, done)

    def kind(self) -> str:
        """
        Что делает?
            Идентификатор типа: "regular".

        Args:
            Не принимает.

        Return:
            str: "regular".

        Raises:
            Не вызывает.
        """
        return "regular"

    def _prefix(self) -> str:
        """
        Что делает?
            Префикс описания: «Обычная:».

        Args:
            Не принимает.

        Return:
            str: "Обычная:".

        Raises:
            Не вызывает.
        """
        return "Обычная:"


class RecurringTask(UrgentTask):
    """
    Что делает?
        Повторяющаяся срочная задача — наследник UrgentTask (второй уровень).
        Демонстрирует цепочку super() через два уровня: __init__ → UrgentTask
        → Task. Добавляет поле repeat_every (дни) и переопределяет kind(),
        _prefix() (через super()) и to_dict() (через super()).

    Args:
        description (str): описание.
        due_date (str): дата YYYY-MM-DD.
        repeat_every (int, optional): период повтора в днях. По умолчанию 1.
        priority (Priority | int, optional): приоритет. По умолчанию 5.
        done (bool, optional): статус. По умолчанию False.

    Return:
        Не возвращает (конструктор).

    Raises:
        TypeError: если repeat_every не int.
        ValueError: если repeat_every <= 0.
    """

    def __init__(self, description: str, due_date: str, repeat_every: int = 1,
                 priority=5, done: bool = False):
        # Цепочка super(): RecurringTask.__init__ -> UrgentTask.__init__ -> Task.__init__
        super().__init__(description, due_date, priority, done)
        self._repeat_every = self._validate_repeat(repeat_every)

    @staticmethod
    def _validate_repeat(value: int) -> int:
        """
        Что делает?
            Валидирует период повтора.

        Args:
            value (int): период в днях.

        Return:
            int: значение.

        Raises:
            TypeError: если не int.
            ValueError: если <= 0.
        """
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("repeat_every должен быть int.")
        if value <= 0:
            raise ValueError("repeat_every должен быть > 0.")
        return value

    @property
    def repeat_every(self) -> int:
        """
        Что делает?
            Возвращает период повтора.

        Args:
            Не принимает.

        Return:
            int: период в днях.

        Raises:
            Не вызывает.
        """
        return self._repeat_every

    def kind(self) -> str:
        """
        Что делает?
            Идентификатор типа: "recurring".

        Args:
            Не принимает.

        Return:
            str: "recurring".

        Raises:
            Не вызывает.
        """
        return "recurring"

    def _prefix(self) -> str:
        """
        Что делает?
            Префикс описания: «СРОЧНО! (повтор)» — через super().

        Args:
            Не принимает.

        Return:
            str: префикс.

        Raises:
            Не вызывает.
        """
        return super()._prefix() + " (повтор)"

    def to_dict(self) -> dict:
        """
        Что делает?
            Сериализует повторяющуюся задачу: через super() получает dict
            UrgentTask (с urgent=True) и добавляет repeat_every.

        Args:
            Не принимает.

        Return:
            dict: словарь с полями + repeat_every.

        Raises:
            Не вызывает.
        """
        data = super().to_dict()
        data["repeat_every"] = self._repeat_every
        return data

    @classmethod
    def _build_from_dict(cls, data: dict) -> "RecurringTask":
        """
        Что делает?
            Восстанавливает RecurringTask из словаря (переопределяет фабрику,
            чтобы передать repeat_every).

        Args:
            data (dict): словарь с полями задачи и repeat_every.

        Return:
            RecurringTask: новый экземпляр.

        Raises:
            KeyError/TypeError/ValueError: при неверных данных.
        """
        return cls(
            description=data["description"],
            due_date=data["due_date"],
            repeat_every=data.get("repeat_every", 1),
            priority=data.get("priority", 5),
            done=data.get("done", False),
        )
