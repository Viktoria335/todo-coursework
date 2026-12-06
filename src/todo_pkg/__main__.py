"""
Модуль __main__.py — запуск пакета как `python -m todo_pkg`.
"""

from .cli import main


if __name__ == "__main__":
    raise SystemExit(main())
