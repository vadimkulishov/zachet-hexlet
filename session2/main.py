#!/usr/bin/env python3

import os
import sys
import sqlite3
import argparse
from pathlib import Path

def _init_database(db_path: str) -> None:
    sql_path = os.path.join(os.path.dirname(__file__), 'db', 'create_db.sql')

    if not os.path.exists(sql_path):
        print(f'Ошибка: не найден файл {sql_path}', file=sys.stderr)
        sys.exit(1)

    with open(sql_path, 'r', encoding='utf-8') as f:
        sql_script = f.read()

    try:
        conn = sqlite3.connect(db_path)
        conn.execute('PRAGMA foreign_keys = ON')
        conn.executescript(sql_script)
        conn.commit()
        conn.close()
        print(f'✓ База данных инициализирована: {db_path}')
    except sqlite3.Error as e:
        print(f'Ошибка инициализации базы данных: {e}', file=sys.stderr)
        sys.exit(1)

def _seed_database_if_empty(db) -> None:
    if db.get_total_count() > 0:
        return

    data_dir = os.path.join(os.path.dirname(__file__), 'data')
    if not os.path.exists(data_dir):
        print(f'⚠ Папка с начальными данными не найдена: {data_dir}')
        return

    try:
        from db.import_data import import_materials, import_suppliers

        print('База данных пуста. Импорт начальных данных...')
        import_suppliers(db, data_dir)
        import_materials(db, data_dir)
    except Exception as e:
        print(f'⚠ Не удалось импортировать начальные данные: {e}', file=sys.stderr)

def main() -> None:
    parser = argparse.ArgumentParser(
        description='Большая пачка — Управление материалами',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''Примеры:
  python main.py                           # использует database.db в текущей директории
  python main.py --db /path/to/custom.db  # использует пользовательскую базу данных
        '''
    )
    parser.add_argument(
        '--db',
        type=str,
        default='database.db',
        help='Путь к файлу базы данных (по умолчанию: database.db)',
    )
    args = parser.parse_args()

    db_path = args.db

    db_dir = os.path.dirname(db_path) or '.'
    Path(db_dir).mkdir(parents=True, exist_ok=True)

    if not os.path.exists(db_path):
        print(f'Инициализация новой базы данных: {db_path}')
        _init_database(db_path)
    else:
        print(f'✓ Используется существующая база данных: {db_path}')

    try:
        from database.db_manager import DatabaseManager
        from ui.main_window import MainWindow

        db = DatabaseManager(db_path)
        _seed_database_if_empty(db)
        app = MainWindow(db)
        app.mainloop()

    except ImportError as e:
        print(
            f'Ошибка импорта: {e}\n'
            f'Убедитесь, что все зависимости установлены:\n'
            f'  pip install -r requirements.txt',
            file=sys.stderr,
        )
        sys.exit(1)
    except Exception as e:
        print(f'Ошибка при запуске приложения: {e}', file=sys.stderr)
        sys.exit(1)

if __name__ == '__main__':
    main()
