"""
Скрипт импорта данных в базу данных "Большая пачка".
Импортирует данные из файлов:
  - supplier_k_import.txt        (поставщики)
  - materials_k_import.csv       (материалы)
  - materialsupplier_k_import.xlsx (связи материал–поставщик)
"""

import sqlite3
import csv
import re
import os
import sys
from datetime import datetime

import openpyxl


# Путь к директории с файлами данных и к базе данных
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_DIR = os.path.join(BASE_DIR, '..', 'data')
DB_PATH = os.path.join(BASE_DIR, '..', 'database.db')
SQL_PATH = os.path.join(BASE_DIR, 'create_db.sql')


def _parse_price(raw: str) -> float:
    """Извлекает числовое значение цены из строки произвольного формата."""
    cleaned = re.sub(r'[^\d.,]', '', raw.strip())
    cleaned = cleaned.replace(',', '.')
    # Убираем лишние точки (оставляем только последнюю)
    parts = cleaned.split('.')
    if len(parts) > 2:
        cleaned = ''.join(parts[:-1]) + '.' + parts[-1]
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def _parse_quantity(raw: str) -> int:
    """Извлекает целое количество из строк вида '978', 'На складе: 978', '978 в наличии'."""
    match = re.search(r'\d+', raw)
    return int(match.group()) if match else 0


def _parse_quality_rating(raw: str) -> int:
    """Извлекает числовое значение рейтинга из строк вида '36 в рейтинге', 'Рейтинг = 20', '64'."""
    match = re.search(r'\d+', raw)
    return int(match.group()) if match else 0


def _parse_date(raw: str) -> str:
    """
    Приводит дату к формату YYYY-MM-DD из различных форматов:
    '20.12.2011', '2012-09-13', '23 декабря 2016 г.', '11 ноября 2018' и т.д.
    """
    raw = raw.strip()

    # Уже в формате YYYY-MM-DD
    if re.match(r'^\d{4}-\d{2}-\d{2}$', raw):
        return raw

    # Формат DD.MM.YYYY
    m = re.match(r'^(\d{2})\.(\d{2})\.(\d{4})$', raw)
    if m:
        return f'{m.group(3)}-{m.group(2)}-{m.group(1)}'

    # Формат с русским названием месяца
    months = {
        'января': '01', 'февраля': '02', 'марта': '03', 'апреля': '04',
        'мая': '05', 'июня': '06', 'июля': '07', 'августа': '08',
        'сентября': '09', 'октября': '10', 'ноября': '11', 'декабря': '12',
    }
    m = re.match(r'(\d{1,2})\s+(\S+)\s+(\d{4})', raw)
    if m:
        day, month_name, year = m.groups()
        month_name = month_name.lower().rstrip('.')
        month = months.get(month_name, '01')
        return f'{year}-{month}-{int(day):02d}'

    return raw


def _normalize_image(raw: str) -> str | None:
    """Возвращает имя файла изображения или None если не указано."""
    if not raw or raw.strip().lower() in ('не указано', 'отсутствует', 'нет', ''):
        return None
    # Оставляем только имя файла
    return os.path.basename(raw.replace('\\', '/'))


def init_database(conn: sqlite3.Connection) -> None:
    """Создаёт таблицы по SQL-скрипту."""
    with open(SQL_PATH, 'r', encoding='utf-8') as f:
        script = f.read()
    conn.executescript(script)
    conn.commit()


def import_suppliers(conn: sqlite3.Connection) -> dict[str, int]:
    """
    Импортирует поставщиков из supplier_k_import.txt.
    Возвращает словарь {name: id}.
    """
    path = os.path.join(DATA_DIR, 'supplier_k_import.txt')
    supplier_ids: dict[str, int] = {}

    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        next(reader)  # пропускаем заголовок
        for row in reader:
            if len(row) < 5:
                continue
            name = row[0].strip()
            s_type = row[1].strip()
            inn = row[2].strip()
            rating = _parse_quality_rating(row[3].strip())
            start_date = _parse_date(row[4].strip())

            cur = conn.execute(
                'INSERT INTO supplier (name, supplier_type, inn, quality_rating, start_date) '
                'VALUES (?, ?, ?, ?, ?)',
                (name, s_type, inn, rating, start_date),
            )
            supplier_ids[name] = cur.lastrowid

    conn.commit()
    print(f'  Поставщики: импортировано {len(supplier_ids)} записей.')
    return supplier_ids


def import_materials(conn: sqlite3.Connection) -> dict[str, int]:
    """
    Импортирует материалы из materials_k_import.csv.
    Создаёт типы материалов на лету.
    Возвращает словарь {title: id}.
    """
    path = os.path.join(DATA_DIR, 'materials_k_import.csv')
    material_ids: dict[str, int] = {}
    type_ids: dict[str, int] = {}

    with open(path, 'r', encoding='utf-8-sig') as f:
        reader = csv.reader(f, delimiter=';')
        next(reader)  # заголовок
        for row in reader:
            if len(row) < 8:
                continue
            title = row[0].strip()
            type_name = row[1].strip()
            image = _normalize_image(row[2])
            price = _parse_price(row[3])
            quantity = _parse_quantity(row[4])
            min_quantity = int(row[5].strip()) if row[5].strip().isdigit() else 0
            package_quantity = int(row[6].strip()) if row[6].strip().isdigit() else 1
            unit = row[7].strip()

            # Создаём тип, если ещё не существует
            if type_name not in type_ids:
                cur = conn.execute(
                    'INSERT OR IGNORE INTO material_type (name) VALUES (?)', (type_name,)
                )
                conn.execute('SELECT id FROM material_type WHERE name = ?', (type_name,))
                row_t = conn.execute(
                    'SELECT id FROM material_type WHERE name = ?', (type_name,)
                ).fetchone()
                type_ids[type_name] = row_t[0]

            cur = conn.execute(
                'INSERT INTO material '
                '(title, material_type_id, image, price, quantity, min_quantity, package_quantity, unit) '
                'VALUES (?, ?, ?, ?, ?, ?, ?, ?)',
                (title, type_ids[type_name], image, price, quantity,
                 min_quantity, package_quantity, unit),
            )
            material_ids[title] = cur.lastrowid

    conn.commit()
    print(f'  Материалы: импортировано {len(material_ids)} записей.')
    return material_ids


def import_material_suppliers(
    conn: sqlite3.Connection,
    material_ids: dict[str, int],
    supplier_ids: dict[str, int],
) -> None:
    """Импортирует связи материал–поставщик из materialsupplier_k_import.xlsx."""
    path = os.path.join(DATA_DIR, 'materialsupplier_k_import.xlsx')
    wb = openpyxl.load_workbook(path)
    ws = wb.active

    count = 0
    for row in ws.iter_rows(min_row=2, values_only=True):
        mat_name, sup_name = row[0], row[1]
        if not mat_name or not sup_name:
            continue
        mat_id = material_ids.get(str(mat_name).strip())
        sup_id = supplier_ids.get(str(sup_name).strip())
        if mat_id and sup_id:
            conn.execute(
                'INSERT OR IGNORE INTO material_supplier (material_id, supplier_id) VALUES (?, ?)',
                (mat_id, sup_id),
            )
            count += 1

    conn.commit()
    print(f'  Связи материал–поставщик: импортировано {count} записей.')


def main() -> None:
    print(f'База данных: {DB_PATH}')

    # Удаляем старую БД, если есть
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    conn.execute('PRAGMA foreign_keys = ON')

    print('Создание таблиц...')
    init_database(conn)

    print('Импорт данных...')
    supplier_ids = import_suppliers(conn)
    material_ids = import_materials(conn)
    import_material_suppliers(conn, material_ids, supplier_ids)

    conn.close()
    print('Импорт завершён успешно.')


if __name__ == '__main__':
    main()
