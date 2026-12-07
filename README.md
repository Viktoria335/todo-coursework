# To-Do List Manager (todo-pkg)

Консольная утилита на Python для управления задачами (to-do list), управления приоритетами и сохранения данных в JSON. 
Проект оформлен как устанавливаемый пакет и использует CLI (интерфейс командной строки) на базе библиотеки argparse.

## Requirements:

- Python (версия 3.9 и выше)
- Встроенные библиотеки: argparse, json, re, datetime, functools

## Installation:

Для установки пакета выполните команду в корневой папке проекта:

```bash
pip install .
```

## Usage

Чтобы запустить программу и посмотреть доступные команды, используйте:

```bash
python bin/todo_cli.py --help
```

Основные команды программы:

**Показать все задачи и отсортировать их:** 
```bash
python bin/todo_cli.py sort
```

**Добавить новую задачу:** 
```bash
python bin/todo_cli.py add "Купить хлеб" --due 2026-12-10 --priority 3
```
(Пример добавления срочной задачи: `python bin/todo_cli.py add "Позвонить" --due 2026-12-07 --kind urgent`)

**Отметить задачу выполненной (по индексу):** 
```bash
python bin/todo_cli.py complete 0
```

**Удалить задачу (по индексу или описанию):** 
```bash
python bin/todo_cli.py remove --index 1
```

**Фильтрация задач по приоритету, дате или регулярному выражению:** 
```bash
python bin/todo_cli.py filter --priority 5
```

**Создать релиз (тег):** 
v0.0.1

## Author

Думова Виктория
```
