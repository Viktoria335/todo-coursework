"""
Модуль task_list.py — коллекция задач с операциями и JSON-хранилищем.

Содержит:
    - TaskList — класс-композиция над list[Task]: добавление, удаление,
      поиск, фильтрация, отметка выполненной, сохранение/загрузка JSON.

Используемые темы семестра:
    - базовые структуры (list, dict, str, set, tuple)
    - функции: позиционные/именованные аргументы, *args, **kwargs, возврат
    - функциональное программирование: filter, лямбды, map
    - ООП: инкапсуляция (_tasks), @property, композиция
    - работа с файлами (JSON), обработка ошибок
    - регулярные выражения (поиск по шаблону в find_regex)
    - валидация
"""

import json
import os
import re
from typing import Iterable, List, Optional

from .task import Task
from .priority import Priority, sort_tasks, filter_by_priority


class TaskList:
    """
    Что делает?
        Коллекция задач с операциями добавления/удаления/поиска/фильтрации/
        сортировки и сохранением в JSON-файл. Реализует композицию: содержит
        список объектов Task (и его подклассов).

    Args:
        tasks (Iterable[Task], optional): начальные задачи. По умолчанию пусто.

    Return:
        Не возвращает (конструктор).

    Raises:
        TypeError: если tasks содержит не объекты Task.
    """

    def __init__(self, tasks: Optional[Iterable[Task]] = None):
        self._tasks: List[Task] = []
        if tasks is not None:
            for task in tasks:
                self.add(task)

    # ---------- @property ----------

    @property
    def tasks(self) -> tuple:
        """
        Что делает?
            Возвращает неизменяемое представление списка задач (кортеж).

        Args:
            Не принимает.

        Return:
            tuple: кортеж объектов Task.

        Raises:
            Не вызывает.
        """
        return tuple(self._tasks)

    @property
    def size(self) -> int:
        """
        Что делает?
            Возвращает количество задач.

        Args:
            Не принимает.

        Return:
            int: количество задач.

        Raises:
            Не вызывает.
        """
        return len(self._tasks)

    # ---------- добавление / удаление ----------

    def add(self, *tasks: Task, **kwargs) -> None:
        """
        Что делает?
            Добавляет одну или несколько задач в коллекцию.
            Принимает *tasks (позиционно) и/или именованный аргумент task=.

        Args:
            *tasks (Task): добавляемые задачи.
            **kwargs: допускается ключ 'task' — одиночная задача.

        Return:
            Не возвращает.

        Raises:
            TypeError: если аргумент не является объектом Task.
            ValueError: если передан и *tasks, и task= одновременно.
        """
        extra = kwargs.pop("task", None)
        if kwargs:
            raise TypeError(f"Неожиданные именованные аргументы: {list(kwargs)}")
        if extra is not None and tasks:
            raise ValueError("Нельзя одновременно передавать *tasks и task=.")
        candidates = list(tasks) if not extra else [extra]
        for item in candidates:
            if not isinstance(item, Task):
                raise TypeError(f"Ожидался Task, получено: {type(item).__name__}")
            self._tasks.append(item)

    def remove(self, index: int) -> Task:
        """
        Что делает?
            Удаляет задачу по индексу и возвращает её.

        Args:
            index (int): индекс задачи в списке (0-based).

        Return:
            Task: удалённая задача.

        Raises:
            TypeError: если index не int.
            IndexError: если индекс вне диапазона.
        """
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("Индекс должен быть int.")
        if index < 0 or index >= len(self._tasks):
            raise IndexError(f"Индекс {index} вне диапазона 0..{len(self._tasks) - 1}.")
        return self._tasks.pop(index)

    def remove_by_description(self, description: str) -> int:
        """
        Что делает?
            Удаляет все задачи с указанным описанием (без учёта регистра).
            Возвращает количество удалённых задач.

        Args:
            description (str): описание для удаления.

        Return:
            int: количество удалённых задач.

        Raises:
            TypeError: если description не строка.
            ValueError: если description пустой.
        """
        if not isinstance(description, str):
            raise TypeError("Описание должно быть строкой.")
        target = description.strip().lower()
        if not target:
            raise ValueError("Описание для удаления не может быть пустым.")
        before = len(self._tasks)
        self._tasks = [t for t in self._tasks if t.description.lower() != target]
        return before - len(self._tasks)

    # ---------- поиск ----------

    def find(self, substring: str) -> List[Task]:
        """
        Что делает?
            Находит задачи, чьё описание содержит подстроку (без учёта регистра).

        Args:
            substring (str): искомая подстрока.

        Return:
            List[Task]: найденные задачи.

        Raises:
            TypeError: если substring не строка.
            ValueError: если substring пустой.
        """
        if not isinstance(substring, str):
            raise TypeError("Подстрока должна быть строкой.")
        needle = substring.strip().lower()
        if not needle:
            raise ValueError("Подстрока для поиска не может быть пустой.")
        return list(filter(lambda t: needle in t.description.lower(), self._tasks))

    def find_regex(self, pattern: str) -> List[Task]:
        """
        Что делает?
            Находит задачи, чьё описание соответствует регулярному выражению.
            Использует re.search.

        Args:
            pattern (str): регулярное выражение.

        Return:
            List[Task]: найденные задачи.

        Raises:
            TypeError: если pattern не строка.
            ValueError: если pattern не компилируется.
        """
        if not isinstance(pattern, str):
            raise TypeError("Шаблон должен быть строкой.")
        try:
            compiled = re.compile(pattern)
        except re.error as exc:
            raise ValueError(f"Некорректное регулярное выражение: {exc}") from exc
        return list(filter(lambda t: compiled.search(t.description) is not None, self._tasks))

    # ---------- отметка выполненной ----------

    def complete(self, index: int) -> Task:
        """
        Что делает?
            Отмечает задачу по индексу выполненной и возвращает её.

        Args:
            index (int): индекс задачи.

        Return:
            Task: отмеченная задача.

        Raises:
            TypeError: если index не int.
            IndexError: если индекс вне диапазона.
        """
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("Индекс должен быть int.")
        if index < 0 or index >= len(self._tasks):
            raise IndexError(f"Индекс {index} вне диапазона 0..{len(self._tasks) - 1}.")
        task = self._tasks[index]
        task.mark_done()
        return task

    # ---------- фильтрация и сортировка ----------

    def filter(self, priority=None, due_date: Optional[str] = None) -> List[Task]:
        """
        Что делает?
            Фильтрует задачи по приоритету и/или дате.
            Если оба аргумента None — возвращает все задачи (копию).

        Args:
            priority (Priority | int | str, optional): целевой приоритет.
            due_date (str, optional): целевая дата YYYY-MM-DD.

        Return:
            List[Task]: отфильтрованные задачи.

        Raises:
            TypeError/ValueError: если аргументы некорректны.
        """
        result: List[Task] = list(self._tasks)
        if priority is not None:
            result = filter_by_priority(result, priority)
        if due_date is not None:
            if not isinstance(due_date, str):
                raise TypeError("Дата должна быть строкой.")
            result = list(filter(lambda t: t.due_date == due_date, result))
        return result

    def sorted(self, by: str = "priority", reverse: bool = True) -> List[Task]:
        """
        Что делает?
            Возвращает отсортированный список задач (делегирует в priority.sort_tasks).

        Args:
            by (str, optional): "priority" | "date" | "both". По умолчанию "priority".
            reverse (bool, optional): направление. По умолчанию True.

        Return:
            List[Task]: новый отсортированный список.

        Raises:
            ValueError: если by некорректен.
        """
        return sort_tasks(self._tasks, by=by, reverse=reverse)

    # ---------- файловое хранилище (JSON) ----------

    def save(self, path: str) -> None:
        """
        Что делает?
            Сохраняет все задачи в JSON-файл. Использует полиморфный to_dict()
            у каждой задачи (работает для Task и подклассов).

        Args:
            path (str): путь к JSON-файлу.

        Return:
            Не возвращает.

        Raises:
            TypeError: если path не строка.
            OSError: при ошибках записи файла.
        """
        if not isinstance(path, str) or not path.strip():
            raise TypeError("Путь должен быть непустой строкой.")
        payload = {"tasks": [task.to_dict() for task in self._tasks]}
        try:
            with open(path, "w", encoding="utf-8") as fh:
                json.dump(payload, fh, ensure_ascii=False, indent=2)
        except OSError as exc:
            raise OSError(f"Не удалось сохранить файл '{path}': {exc}") from exc

    @classmethod
    def load(cls, path: str) -> "TaskList":
        """
        Что делает?
            Загружает задачи из JSON-файла. Восстанавливает полиморфные типы
            через Task.from_dict (kind=urgent/regular/task).

        Args:
            path (str): путь к JSON-файлу.

        Return:
            TaskList: новая коллекция с загруженными задачами.

        Raises:
            TypeError: если path не строка.
            FileNotFoundError: если файла нет.
            ValueError: если содержимое файла некорректно.
            OSError: при ошибках чтения.
        """
        if not isinstance(path, str) or not path.strip():
            raise TypeError("Путь должен быть непустой строкой.")
        if not os.path.exists(path):
            raise FileNotFoundError(f"Файл не найден: '{path}'.")
        try:
            with open(path, "r", encoding="utf-8") as fh:
                payload = json.load(fh)
        except OSError as exc:
            raise OSError(f"Не удалось прочитать файл '{path}': {exc}") from exc
        except json.JSONDecodeError as exc:
            raise ValueError(f"Некорректный JSON в '{path}': {exc}") from exc
        if not isinstance(payload, dict) or "tasks" not in payload:
            raise ValueError("Ожидался объект с ключом 'tasks'.")
        tasks_data = payload["tasks"]
        if not isinstance(tasks_data, list):
            raise ValueError("Ключ 'tasks' должен содержать список.")
        instance = cls()
        for item in tasks_data:
            instance.add(Task.from_dict(item))
        return instance

    # ---------- представление ----------

    def __len__(self) -> int:
        """
        Что делает?
            Количество задач (для len()).

        Args:
            Не принимает.

        Return:
            int: количество задач.

        Raises:
            Не вызывает.
        """
        return len(self._tasks)

    def __iter__(self):
        """
        Что делает?
            Итератор по задачам.

        Args:
            Не принимает.

        Return:
            Итератор по объектам Task.

        Raises:
            Не вызывает.
        """
        return iter(self._tasks)

    def __getitem__(self, index: int) -> Task:
        """
        Что делает?
            Доступ к задаче по индексу.

        Args:
            index (int): индекс.

        Return:
            Task: задача.

        Raises:
            IndexError: если индекс вне диапазона.
        """
        return self._tasks[index]

    def __repr__(self) -> str:
        """
        Что делает?
            Отладочное представление коллекции.

        Args:
            Не принимает.

        Return:
            str: repr-строка.

        Raises:
            Не вызывает.
        """
        return f"TaskList(size={len(self._tasks)})"
