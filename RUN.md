# RUN.md — инструкция по запуску и публикации `todo-pkg`

Пошаговое руководство: от чистого окружения до работающего CLI и
опубликованного GitHub-репозитория с тегом версии. Все команды — только
через `python`, `pip`, `git`; `sys` в коде не используется.

- Пакет: `todo-pkg`
- Версия: `1.0.0`
- Python: `>= 3.9`

---

## 0. Что нужно заранее

- **Python 3.9+** и **pip** в `PATH`:

  ```bash
  python --version     # ожидается 3.9+
  pip --version
  ```

- **Git** (для публикации на GitHub):

  ```bash
  git --version
  ```

- Аккаунт на **GitHub** (для шага 9).

---

## 1. Получить исходники

Вариант A — клонировать готовый репозиторий:

```bash
git clone https://github.com/<username>/todo-coursework.git
cd todo-coursework
```

Вариант B — распаковать архив и перейти в каталог:

```bash
cd /путь/к/todo-coursework
```

Проверить структуру:

```bash
ls
# pyproject.toml  README.md  DOCS.md  RUN.md  LICENSE  src/
```

---

## 2. Создать и активировать виртуальное окружение

### Linux / macOS

```bash
python -m venv .venv
source .venv/bin/activate
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### Windows (cmd)

```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

Признак активации — префикс `(.venv)` в приглашении. Проверка:

```bash
python --version      # та же версия, что и системная (3.9+)
pip --version         # pip из .venv
```

> Если в PowerShell блокируется запуск скриптов:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` (однократно).

---

## 3. Установить пакет через `pip`

```bash
pip install --upgrade pip
pip install .
```

Что происходит:

1. `pip` читает `pyproject.toml` (PEP 517/621).
2. Поднимает изолированное build-окружение, ставит `setuptools`/`wheel`.
3. Собирает пакет из `src/todo_pkg/`.
4. Устанавливает его в `.venv/lib/.../site-packages/`.
5. Создаёт console-script `todo` (из `[project.scripts]`) в `.venv/bin/`
   (Linux/macOS) или `.venv\Scripts\` (Windows).

Проверка установки:

```bash
pip show todo-pkg
# Name: todo-pkg
# Version: 1.0.0
# ...

todo --help
```

Ожидаемый вывод `todo --help`:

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

### Режим разработки (опционально)

```bash
pip install -e .
```

Изменения в `src/todo_pkg/` сразу видны без переустановки. Удобно при правках.

### С dev-зависимостями (pytest)

```bash
pip install ".[dev]"
```

### Запуск без установки (опционально)

Из корня проекта:

```bash
python -m todo_pkg --help
python -m todo_pkg add "тест" --due 2026-12-31
```

Работает благодаря `src/todo_pkg/__main__.py` — но требует, чтобы `src/`
был в `PYTHONPATH` или пакет установлен. Надёжнее — `pip install .` (шаг 3).

---

## 4. Демонстрация всех 5 функций

Все команды выполняются в активированном `.venv`, в каталоге, где можно
создать `tasks.json` (например, `~/todo-demo`).

```bash
mkdir -p ~/todo-demo && cd ~/todo-demo
```

### 4.1. Добавить задачу (функция 1)

```bash
todo add "купить хлеб" --due 2026-12-10 --priority 3
todo add "позвонить в банк" --due 2026-12-07 --kind urgent
todo add "полить цветы" --due 2026-12-08 --kind regular
todo add "оплатить интернет" --due 2026-12-01 --kind recurring --repeat 30
```

Ожидаемо: `[ok] добавлено: ...`, `[ok] всего задач: N -> tasks.json`.

### 4.2. Отметить выполненной (функция 2)

```bash
todo complete 0
# [ok] выполнено: [x] купить хлеб (до 2026-12-10, приоритет 3)
```

### 4.3. Удалить (функция 3)

```bash
todo remove --index 1
# [ok] удалено: Обычная: [ ] полить цветы (...)

todo remove --description "купить хлеб"
# [ok] удалено по описанию: 1
```

### 4.4. Фильтрация (функция 4)

```bash
todo filter --priority 5
todo filter --date 2026-12-07
todo filter --priority 5 --date 2026-12-07
todo filter --regex "банк|интернет" --out urgent.txt
```

### 4.5. Сортировка (функция 5)

```bash
todo sort --by priority
todo sort --by date --ascending
todo sort --by both --stats
```

Проверить содержимое файла:

```bash
cat tasks.json        # Linux/macOS
type tasks.json       # Windows
```

Должен быть JSON вида `{"tasks": [ {...}, ... ]}` с полями `kind`,
`description`, `due_date`, `priority`, `done` (+ `urgent`, `repeat_every`
для подклассов).

---

## 5. Проверка обработки ошибок

```bash
# неверная дата → код 2 (argparse)
todo add "тест" --due 2026-13-40
# error: argument --due: дата '2026-13-40' не соответствует формату YYYY-MM-DD

# неверный индекс → код 1 (перехвачено @catch_errors)
todo complete 99
# [log] команда: complete
# [ошибка] Индекс 99 вне диапазона 0..2.

# битый JSON → код 1
echo "{not json" > broken.json
todo --file broken.json sort
# [log] команда: sort
# [ошибка] Некорректный JSON в 'broken.json': ...
```

Проверить код возврата (Linux/macOS):

```bash
todo complete 99; echo "exit=$?"
# exit=1
```

---

## 6. Сборка дистрибутивов (wheel + sdist)

```bash
pip install build
python -m build
ls dist/
# todo_pkg-1.0.0-py3-none-any.whl
# todo_pkg-1.0.0.tar.gz
```

Установка из собранного wheel (проверка «чистой» установки):

```bash
python -m venv /tmp/venv-check
source /tmp/venv-check/bin/activate      # Windows: \Scripts\activate
pip install dist/todo_pkg-1.0.0-py3-none-any.whl
todo --help
deactivate
```

---

## 7. Инициализация Git-репозитория

Если проект ещё не под Git:

```bash
cd /путь/к/todo-coursework
git init
git branch -M main
```

Создать `.gitignore` (рекомендуется):

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
build/
dist/
.venv/
venv/

# Данные и артефакты
tasks.json
*.json.tmp
urgent.txt

# IDE
.idea/
.vscode/
```

Добавить и закоммитить:

```bash
git add .
git status
git commit -m "Initial commit: todo-pkg 1.0.0"
```

---

## 8. Публикация на GitHub

### 8.1. Создать пустой репозиторий на GitHub

На <https://github.com/new>:

- Repository name: `todo-coursework`
- Visibility: Public
- **Не** добавлять README/LICENSE/.gitignore (они уже есть локально).

### 8.2. Привязать remote и запушить

```bash
git remote add origin https://github.com/<username>/todo-coursework.git
git push -u origin main
```

Проверка:

```bash
git remote -v
git log --oneline -n 3
```

Открыть <https://github.com/<username>/todo-coursework> — все файлы на месте,
README отображается на главной.

---

## 9. Тег версии

Версия — **1.0.0** (semver). Ставим тег и пушим:

```bash
git tag -a v1.0.0 -m "Release 1.0.0: полный CLI, все 5 функций, JSON"
git push origin v1.0.0
```

Проверка:

```bash
git tag                 # v1.0.0
git show v1.0.0 --stat  # аннотация + файлы
```

На GitHub: вкладка **Releases → Create release → Choose a tag: v1.0.0** →
заголовок `1.0.0`, описание:

```
Первый стабильный релиз.

- CLI `todo` с подкомандами add/complete/remove/filter/sort
- JSON-хранилище с обработкой ошибок
- Иерархия Task → UrgentTask/RegularTask, RecurringTask(UrgentTask)
- Priority, сортировка, map/filter/reduce, декораторы
- Установка: pip install .
- Без внешних зависимостей, без sys
```

При необходимости приложить `dist/todo_pkg-1.0.0-py3-none-any.whl` и
`dist/todo_pkg-1.0.0.tar.gz` к релизу.

### Как выпускать следующие версии (semver)

| Изменение | Версия |
|-----------|--------|
| Ломающее изменение API/CLI | `2.0.0` |
| Новая функция (обратно совместимо) | `1.1.0` |
| Исправление бага | `1.0.1` |

Для нового релиза:

1. Обновить `version` в `pyproject.toml` и `__version__` в `src/todo_pkg/__init__.py`.
2. `git commit -am "Bump version to X.Y.Z"`
3. `git tag -a vX.Y.Z -m "Release X.Y.Z"`
4. `git push && git push origin vX.Y.Z`
5. Создать Release на GitHub.

---

## 10. Чек-лист сдачи

- [ ] Python 3.9+ и pip доступны
- [ ] `.venv` создан и активирован
- [ ] `pip install .` завершился без ошибок
- [ ] `pip show todo-pkg` показывает `Version: 1.0.0`
- [ ] `todo --help` печатает подкоманды
- [ ] Все 5 функций продемонстрированы (§4)
- [ ] Обработка ошибок проверена (§5)
- [ ] `python -m build` создаёт wheel и sdist (§6)
- [ ] `git push` выполнен, репозиторий публичный (§8)
- [ ] Тег `v1.0.0` запушен и виден в Releases (§9)
- [ ] В коде нет `import sys` / `sys.*` (см. `DOCS.md` §9)

---

## 11. Частые проблемы

| Симптом | Причина | Решение |
|---------|---------|---------|
| `todo: command not found` | venv не активирован или пакет не установлен | Активировать `.venv`, `pip install .` |
| `ModuleNotFoundError: todo_pkg` | запуск без установки и без `src` в пути | `pip install -e .` или `python -m todo_pkg` из корня |
| `error: externally-managed-environment` | системный Python (PEP 668) | Работать в venv (шаг 2) |
| `Set-ExecutionPolicy` в PowerShell | политика запуска скриптов | `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` |
| `pip install .` падает на сборке | старый pip/setuptools | `pip install --upgrade pip setuptools wheel` |
| `[ошибка] Некорректный JSON ...` | битый `tasks.json` | Исправить JSON или указать другой `--file` |
| `error: argument --due ...` | формат даты не `YYYY-MM-DD` | Исправить дату (argparse вернёт код 2) |
