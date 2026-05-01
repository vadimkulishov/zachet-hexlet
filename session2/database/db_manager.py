
import sqlite3
import os
from datetime import datetime
from typing import Optional

from models.material import Material
from models.supplier import Supplier

class DatabaseManager:

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path
        self._ensure_schema()





    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self._db_path)
        conn.row_factory = sqlite3.Row
        conn.execute('PRAGMA foreign_keys = ON')
        return conn

    def _ensure_schema(self) -> None:
        sql_path = os.path.join(os.path.dirname(__file__), '..', 'db', 'create_db.sql')
        if not os.path.exists(sql_path):
            return
        with open(sql_path, 'r', encoding='utf-8') as f:
            script = f.read()
        with self._connect() as conn:
            conn.executescript(script)





    def get_all_material_types(self) -> list[dict]:
        with self._connect() as conn:
            rows = conn.execute('SELECT id, name FROM material_type ORDER BY name').fetchall()
        return [dict(r) for r in rows]

    def get_or_create_material_type(self, name: str) -> int:
        with self._connect() as conn:
            row = conn.execute(
                'SELECT id FROM material_type WHERE name = ?', (name,)
            ).fetchone()
            if row:
                return row['id']
            cur = conn.execute('INSERT INTO material_type (name) VALUES (?)', (name,))
            return cur.lastrowid





    def get_materials(
        self,
        search: str = '',
        type_id: Optional[int] = None,
        sort_column: str = 'title',
        sort_asc: bool = True,
    ) -> list[Material]:
        allowed_columns = {'title', 'quantity', 'price'}
        col = sort_column if sort_column in allowed_columns else 'title'
        order = 'ASC' if sort_asc else 'DESC'

        query = '''
            SELECT m.id, m.title, m.material_type_id, mt.name AS material_type_name,
                   m.image, m.price, m.quantity, m.min_quantity,
                   m.package_quantity, m.unit, m.description
            FROM material m
            JOIN material_type mt ON mt.id = m.material_type_id
            WHERE 1=1
        '''
        params: list = []

        if search:
            query += ' AND (m.title LIKE ? OR m.description LIKE ?)'
            like = f'%{search}%'
            params.extend([like, like])

        if type_id is not None:
            query += ' AND m.material_type_id = ?'
            params.append(type_id)

        query += f' ORDER BY m.{col} {order}'

        with self._connect() as conn:
            rows = conn.execute(query, params).fetchall()

        return [self._row_to_material(r) for r in rows]

    def get_material_by_id(self, material_id: int) -> Optional[Material]:
        query = '''
            SELECT m.id, m.title, m.material_type_id, mt.name AS material_type_name,
                   m.image, m.price, m.quantity, m.min_quantity,
                   m.package_quantity, m.unit, m.description
            FROM material m
            JOIN material_type mt ON mt.id = m.material_type_id
            WHERE m.id = ?
        '''
        with self._connect() as conn:
            row = conn.execute(query, (material_id,)).fetchone()
        return self._row_to_material(row) if row else None

    def add_material(self, data: dict) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                '''INSERT INTO material
                   (title, material_type_id, image, price, quantity,
                    min_quantity, package_quantity, unit, description)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)''',
                (
                    data['title'], data['material_type_id'], data.get('image'),
                    data['price'], data['quantity'], data['min_quantity'],
                    data['package_quantity'], data['unit'], data.get('description'),
                ),
            )
            material_id = cur.lastrowid
            self._log_quantity_change(conn, material_id, data['quantity'], 'Начальный остаток')
        return material_id

    def update_material(self, material_id: int, data: dict) -> None:
        old = self.get_material_by_id(material_id)
        with self._connect() as conn:
            conn.execute(
                '''UPDATE material
                   SET title=?, material_type_id=?, image=?, price=?,
                       quantity=?, min_quantity=?, package_quantity=?, unit=?, description=?
                   WHERE id=?''',
                (
                    data['title'], data['material_type_id'], data.get('image'),
                    data['price'], data['quantity'], data['min_quantity'],
                    data['package_quantity'], data['unit'], data.get('description'),
                    material_id,
                ),
            )
            if old and old.quantity != data['quantity']:
                delta = data['quantity'] - old.quantity
                self._log_quantity_change(conn, material_id, delta, 'Редактирование')

    def delete_material(self, material_id: int) -> None:
        with self._connect() as conn:
            conn.execute('DELETE FROM material WHERE id = ?', (material_id,))

    def update_min_quantity_bulk(self, material_ids: list[int], new_min_qty: int) -> None:
        with self._connect() as conn:
            conn.executemany(
                'UPDATE material SET min_quantity = ? WHERE id = ?',
                [(new_min_qty, mid) for mid in material_ids],
            )

    def get_total_count(self) -> int:
        with self._connect() as conn:
            return conn.execute('SELECT COUNT(*) FROM material').fetchone()[0]





    def get_all_suppliers(self) -> list[Supplier]:
        with self._connect() as conn:
            rows = conn.execute(
                'SELECT id, name, supplier_type, inn, quality_rating, start_date '
                'FROM supplier ORDER BY name'
            ).fetchall()
        return [self._row_to_supplier(r) for r in rows]

    def add_supplier(
        self,
        name: str,
        supplier_type: Optional[str] = None,
        inn: Optional[str] = None,
        quality_rating: Optional[int] = None,
        start_date: Optional[str] = None,
    ) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                'INSERT INTO supplier (name, supplier_type, inn, quality_rating, start_date) '
                'VALUES (?, ?, ?, ?, ?)',
                (name, supplier_type, inn, quality_rating, start_date),
            )
            return cur.lastrowid

    def get_suppliers_for_material(self, material_id: int) -> list[Supplier]:
        query = '''
            SELECT s.id, s.name, s.supplier_type, s.inn, s.quality_rating, s.start_date
            FROM supplier s
            JOIN material_supplier ms ON ms.supplier_id = s.id
            WHERE ms.material_id = ?
            ORDER BY s.name
        '''
        with self._connect() as conn:
            rows = conn.execute(query, (material_id,)).fetchall()
        return [self._row_to_supplier(r) for r in rows]

    def add_supplier_to_material(self, material_id: int, supplier_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                'INSERT OR IGNORE INTO material_supplier (material_id, supplier_id) VALUES (?, ?)',
                (material_id, supplier_id),
            )

    def remove_supplier_from_material(self, material_id: int, supplier_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                'DELETE FROM material_supplier WHERE material_id = ? AND supplier_id = ?',
                (material_id, supplier_id),
            )





    @staticmethod
    def _row_to_material(row: sqlite3.Row) -> Material:
        return Material(
            id=row['id'],
            title=row['title'],
            material_type_id=row['material_type_id'],
            material_type_name=row['material_type_name'],
            image=row['image'],
            price=float(row['price']),
            quantity=int(row['quantity']),
            min_quantity=int(row['min_quantity']),
            package_quantity=int(row['package_quantity']),
            unit=row['unit'] or '',
            description=row['description'],
        )

    @staticmethod
    def _row_to_supplier(row: sqlite3.Row) -> Supplier:
        return Supplier(
            id=row['id'],
            name=row['name'],
            supplier_type=row['supplier_type'],
            inn=row['inn'],
            quality_rating=row['quality_rating'],
            start_date=row['start_date'],
        )

    @staticmethod
    def _log_quantity_change(
        conn: sqlite3.Connection,
        material_id: int,
        change_amount: int,
        comment: str,
    ) -> None:
        conn.execute(
            'INSERT INTO material_quantity_history (material_id, change_date, change_amount, comment) '
            'VALUES (?, ?, ?, ?)',
            (material_id, datetime.now().isoformat(), change_amount, comment),
        )
