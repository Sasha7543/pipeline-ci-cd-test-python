# Лабораторна робота №2: Pipeline CI/CD - Test

## Тема

Pipeline CI/CD: Test.

## Мета

Ознайомлення з принципами модульного тестування на Python та
автоматизацією запуску тестів і лінтингу в CI/CD pipeline.

## Обраний рівень

Складний рівень, max = 12 балів.

Обрана гра: `DuckHunt`.

Гра має графічний інтерфейс, реалізований за допомогою бібліотеки `pygame`.

## Застосунок

Проєкт містить гру Duck Hunt:

- рухома качка летить по екрану;
- гравець стріляє по качці мишею;
- за влучання додаються очки;
- за промахи або качку, що вилетіла за межі екрана, збільшується лічильник
  промахів;
- гра завершується після закінчення часу або після максимальної кількості
  промахів;
- після завершення гру можна перезапустити.

Основні файли:

- `src/duckhunt/core.py` - логіка гри, яку покривають unit-тести;
- `src/duckhunt/main.py` - графічний інтерфейс на `pygame`;
- `tests/test_duckhunt_core.py` - тести Pytest.

## Запуск гри

Для `pygame` рекомендовано Python 3.11 або 3.12.

```powershell
py -3.11 -m venv .venv-pygame
.\.venv-pygame\Scripts\Activate.ps1
pip install -r requirements.txt
.\scripts\run_game.ps1
```

## Використані інструменти Pytest

- fixtures: підготовка гри та тестової качки;
- parametrization: перевірка hitbox та відбиття від меж екрана;
- mocking: підміна `random.uniform` для перевірки випадкового створення качки;
- test markers: маркер `slow` для сценарію завершення гри за таймером.

## Локальний Pipeline CI/CD

Pipeline складається з двох етапів:

1. запуск тестів Pytest;
2. перевірка стилю коду Flake8.

Запуск:

```powershell
.\scripts\run_pipeline.ps1
```

Після виконання створюються HTML-звіти:

- `reports/pytest-report.html`;
- `reports/flake8-report/index.html`.

## GitHub Actions

Workflow розміщений у `.github/workflows/python-ci.yml`.

Workflow автоматично запускається після кожного `push` та для кожного
`pull_request`. Він:

1. встановлює Python;
2. встановлює залежності з `requirements.txt`;
3. запускає тести Pytest;
4. запускає Flake8;
5. додає HTML-звіти як artifact `ci-reports`.
