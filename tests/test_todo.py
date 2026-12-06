import pytest
from todo_pkg.task import Task, UrgentTask
from todo_pkg.priority import Priority
from todo_pkg.task_list import TaskList

def test_create_task():
    """Тест: создание обычной задачи и проверка её полей."""
    task = Task("Купить хлеб", "2026-12-10", priority=3)
    assert task.description == "Купить хлеб"
    assert int(task.priority) == 3
    assert task.done is False

def test_urgent_task():
    """Тест: создание срочной задачи (приоритет по умолчанию 5)."""
    task = UrgentTask("Срочно!", "2026-12-07")
    assert task.kind() == "urgent"
    assert int(task.priority) == 5

def test_priority_validation():
    """Тест: валидация приоритета (значение больше 5 должно вызывать ошибку)."""
    with pytest.raises(ValueError):
        Priority(10) # Приоритет больше 5

def test_task_list_add():
    """Тест: добавление задачи в коллекцию TaskList."""
    tl = TaskList()
    t1 = Task("Задача 1", "2026-12-10", priority=2)
    tl.add(t1)
    assert tl.size == 1
    assert tl[0].description == "Задача 1"

def test_filter_by_priority():
    """Тест: фильтрация задач по приоритету."""
    tl = TaskList()
    tl.add(Task("Низкий", "2026-12-10", priority=1))
    tl.add(Task("Высокий", "2026-12-10", priority=5))
    filtered = tl.filter(priority=5)
    assert len(filtered) == 1
    assert filtered[0].description == "Высокий"
  
