# Пошаговая публикация finance-cli в GitHub

Методичка просит публичный репозиторий, не менее 6 коммитов Conventional Commits и не менее 2 feature-веток, слитых в `main`. Ниже готовый сценарий. Выполнять команды из корня `finance-cli` в Ubuntu.

## 1. Создать пустой репозиторий на GitHub

На GitHub создай новый **публичный** репозиторий с названием `finance-cli`. Не добавляй при создании README, LICENSE или `.gitignore`, потому что они уже есть в локальном проекте.

## 2. Инициализировать Git и сделать первый коммит

```bash
git init -b main
git config user.name "Твоё Имя"
git config user.email "твой-email@example.com"
git add README.md LICENSE .gitignore requirements.txt pyproject.toml data/transactions.json data/transactions.csv
git commit -m "chore: initialize finance-cli project"
```

## 3. Первая feature-ветка: ядро, фильтры и конвейер

```bash
git switch -c feature/finance-core
git add src/financecli/__init__.py src/financecli/analyzers src/financecli/factories src/financecli/decorators src/financecli/pipeline
git commit -m "feat: implement finance tracking core"
git switch main
git merge --no-ff feature/finance-core -m "merge: finance core"
```

## 4. Вторая feature-ветка: CLI и логирование

```bash
git switch -c feature/cli-logging
git add main.py src/financecli/logger.py
git commit -m "feat: add cli and logging"
git switch main
git merge --no-ff feature/cli-logging -m "merge: cli and logging"
```

## 5. Добавить тесты, профилирование и документы отдельными коммитами

```bash
git add tests
git commit -m "test: add finance tracker unit tests"

git add profiling
git commit -m "perf: add profiling benchmarks"

git add REPORT.md PRESENTATION.md GIT_WORKFLOW.md presentation examples .github
git commit -m "docs: add report presentation and ci workflow"
```

В результате будут 6 обычных коммитов и 2 merge-коммита; в истории останутся обе feature-ветки.

## 6. Проверить историю и состояние

```bash
git log --graph --oneline --all
git status -sb
```

Проверь, что рабочее дерево чистое и в графе видны `feature/finance-core` и `feature/cli-logging`.

## 7. Подключить GitHub и отправить проект

Подставь свой URL репозитория:

```bash
git remote add origin https://github.com/closedseome/finance-cli.git
git push -u origin main
git push -u origin feature/finance-core
git push -u origin feature/cli-logging
```

После отправки открой страницу репозитория и проверь, что он публичный. В `README.md` и `REPORT.md` вставь фактическую ссылку.

## 8. Финальная проверка после публикации

```bash
python main.py --help
python -m pytest tests/ -v
coverage run -m pytest tests/ -v
coverage report --fail-under=75
python profiling/benchmark.py
python profiling/profile_app.py
```

Также проверь запуск после клонирования репозитория в другую папку. Это имитирует проверку преподавателем.
