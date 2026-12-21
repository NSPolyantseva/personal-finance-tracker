# Программа учета и анализа личных финансов

Учебный ИТ-проект по дисциплине «Проектная деятельность в ИТ» (вариант П).

## Быстрый запуск
```bash
python main.py report --month 2026-12
python main.py budget-status --month 2026-12
python -m unittest discover -s tests -v
```

## Структура веток по ИСР
- `main` — стабильный релиз `v1.0.0`
- `develop` — интеграционная ветка
- `stage/01-initiation` ... `stage/06-deployment` — этапы жизненного цикла ИС
- `feature/transactions`, `feature/analytics` — функциональные ветки реализации

## Лицензия
Учебный проект.
