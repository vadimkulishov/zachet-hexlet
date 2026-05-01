# Сессия 1 — База данных «Большая пачка»

## Описание
Скрипты создания и наполнения базы данных для подсистемы управления материалами компании «Большая пачка».

## Структура репозитория
```
├── db/
│   ├── create_db.sql      — DDL-скрипт создания таблиц
│   ├── import_data.py     — скрипт импорта данных
│   └── generate_erd.py    — генератор ER-диаграммы (PDF)
├── data/
│   ├── materials_k_import.csv
│   ├── materialsupplier_k_import.xlsx
│   └── supplier_k_import.txt
└── ERD_01.pdf             — ER-диаграмма (генерируется скриптом)
```

## Схема базы данных
| Таблица | Описание |
|---|---|
| `material_type` | Типы материалов |
| `supplier` | Поставщики |
| `material` | Материалы (сырьё) |
| `material_supplier` | Связь материал–поставщик (M:N) |
| `material_quantity_history` | История изменений остатков |

## Запуск

### Установка зависимостей
```bash
pip install openpyxl matplotlib
```

### Создание БД и импорт данных
```bash
cd db
python import_data.py
```
База данных создаётся в файле `database.db` в корне репозитория.

### Генерация ER-диаграммы
```bash
cd db
python generate_erd.py
```
Файл `ERD_01.pdf` сохраняется в корне репозитория.

## Автор
vadimkulishov — vadimkulishov05@gmail.com
