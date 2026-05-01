#!/usr/bin/env python3

import os
import sys
import re
import csv


sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db_manager import DatabaseManager

def parse_number(value: str) -> int | None:
    if not value or isinstance(value, (int, float)):
        return None

    match = re.search(r'\d+', str(value).strip())
    return int(match.group()) if match else None

def parse_float(value: str) -> float:
    if isinstance(value, (int, float)):
        return float(value)

    match = re.search(r'[\d.]+', str(value).replace(',', '.').strip())
    return float(match.group()) if match else 0.0

def choose_material_image(title: str, fallback: str | None = None) -> str | None:
    normalized = title.lower()

    def pick(images: list[str]) -> str:
        match = re.search(r'(\d+)x(\d+)', normalized)
        if match:
            index = int(match.group(1)) * 4 + int(match.group(2))
        else:
            index = sum(ord(ch) for ch in normalized)
        return images[index % len(images)]

    if 'нить' in normalized:
        if 'белый' in normalized:
            return pick(['image_3.jpeg', 'image_21.jpeg'])
        if 'зеленый' in normalized:
            return pick(['image_24.jpeg'])
        if 'серый' in normalized:
            return pick(['image_11.jpeg', 'image_23.jpeg', 'image_16.jpeg'])
        if 'синий' in normalized:
            return pick(['image_2.jpeg', 'image_19.jpeg', 'image_22.jpeg'])
        if 'цветной' in normalized:
            return pick(['image_6.jpeg', 'image_1.jpeg', 'image_8.jpeg'])
        return pick(['image_23.jpeg'])

    if 'гранулы' in normalized:
        if 'белый' in normalized:
            return pick(['image_7.jpeg', 'image_4.jpeg'])
        if 'зеленый' in normalized:
            return pick(['image_12.jpeg', 'image_20.jpeg'])
        if 'серый' in normalized:
            return pick(['image_16.jpeg', 'image_5.jpeg', 'image_13.jpeg'])
        if 'синий' in normalized:
            return pick(['image_20.jpeg', 'image_9.jpeg'])
        if 'цветной' in normalized:
            return pick(['image_1.jpeg', 'image_8.jpeg', 'image_20.jpeg'])
        return pick(['image_8.jpeg'])

    if 'краска' in normalized:
        if 'белый' in normalized:
            return pick(['image_21.jpeg', 'image_3.jpeg'])
        if 'зеленый' in normalized:
            return pick(['image_9.jpeg', 'image_24.jpeg'])
        if 'серый' in normalized:
            return pick(['image_18.jpeg', 'image_16.jpeg'])
        if 'синий' in normalized:
            return pick(['image_9.jpeg', 'image_2.jpeg', 'image_19.jpeg'])
        if 'цветной' in normalized:
            return pick(['image_10.jpeg', 'image_14.jpeg', 'image_15.jpeg', 'image_17.jpeg', 'image_6.jpeg'])
        return pick(['image_14.jpeg'])

    return fallback

def import_suppliers(db: DatabaseManager, data_dir: str) -> None:
    supplier_file = os.path.join(data_dir, 'supplier_k_import.txt')

    if not os.path.exists(supplier_file):
        print(f'⚠ Файл поставщиков не найден: {supplier_file}')
        return

    print('📥 Импорт поставщиков...')
    suppliers_added = 0

    with open(supplier_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()


    for line in lines[1:]:
        parts = [p.strip() for p in line.split(',')]
        if len(parts) < 2:
            continue

        name = parts[0] if parts[0] else 'Неизвестный поставщик'
        supplier_type = parts[1] if len(parts) > 1 else None
        inn = parts[2] if len(parts) > 2 else None
        quality_rating_str = parts[3] if len(parts) > 3 else None
        start_date = parts[4] if len(parts) > 4 else None


        quality_rating = parse_number(quality_rating_str) if quality_rating_str else None


        if start_date:
            start_date = start_date.strip()

        try:
            db.add_supplier(
                name=name,
                supplier_type=supplier_type,
                inn=inn,
                quality_rating=quality_rating,
                start_date=start_date,
            )
            suppliers_added += 1
        except Exception as e:
            print(f'⚠ Ошибка при добавлении поставщика "{name}": {e}')

    print(f'✓ Добавлено поставщиков: {suppliers_added}')

def import_materials(db: DatabaseManager, data_dir: str) -> None:
    materials_file = os.path.join(data_dir, 'materials_k_import.csv')

    if not os.path.exists(materials_file):
        print(f'⚠ Файл материалов не найден: {materials_file}')
        return

    print('📥 Импорт материалов...')
    materials_added = 0

    with open(materials_file, 'r', encoding='utf-8-sig', newline='') as f:
        reader = csv.DictReader(f, delimiter=';')

        for row in reader:
            title = row.get('Наименование материала', '').strip()
            if not title:
                continue

            material_type_name = row.get('Тип материала', '').strip() or 'Без типа'
            image = row.get('Изображение', '').strip()
            if image.lower() in {'', 'не указано', 'отсутствует', 'нет'}:
                image = None
            else:
                image = os.path.basename(image.replace('\\', '/'))
            image = choose_material_image(title, image)

            price = parse_float(row.get('Цена', '0'))
            quantity = parse_number(row.get('Количество на складе', '0')) or 0
            min_quantity = parse_number(row.get('Минимальное количество', '0')) or 0
            package_quantity = parse_number(row.get('Количество в упаковке', '1')) or 1
            unit = row.get('Единица измерения', '').strip() or 'шт'

            try:
                material_type_id = db.get_or_create_material_type(material_type_name)

                material_data = {
                    'title': title,
                    'material_type_id': material_type_id,
                    'image': image,
                    'price': price,
                    'quantity': quantity,
                    'min_quantity': min_quantity,
                    'package_quantity': package_quantity,
                    'unit': unit,
                    'description': None,
                }
                db.add_material(material_data)
                materials_added += 1
            except Exception as e:
                print(f'⚠ Ошибка при добавлении материала "{title}": {e}')

    print(f'✓ Добавлено материалов: {materials_added}')

def main() -> None:
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    data_dir = os.path.join(project_root, 'data')

    if not os.path.exists(data_dir):
        print(f'❌ Папка с данными не найдена: {data_dir}')
        return

    db_path = os.path.join(project_root, 'database.db')

    print(f'📂 Папка данных: {data_dir}')
    print(f'🗄 База данных: {db_path}')
    print()

    try:
        db = DatabaseManager(db_path)

        import_suppliers(db, data_dir)
        print()
        import_materials(db, data_dir)

        print()
        print('✅ Импорт завершён!')

    except Exception as e:
        print(f'❌ Ошибка: {e}')
        sys.exit(1)

if __name__ == '__main__':
    main()
