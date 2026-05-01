"""
Генератор ER-диаграммы базы данных "Большая пачка".
Создаёт файл ERD_01.pdf с таблицами, атрибутами, ключами и связями.
"""

import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyArrowPatch


# --- Описание таблиц ---
TABLES = {
    'material_type': {
        'pos': (1.0, 7.0),
        'attrs': [
            ('PK', 'id', 'INTEGER'),
            ('',   'name', 'TEXT'),
        ],
    },
    'material': {
        'pos': (5.0, 7.0),
        'attrs': [
            ('PK', 'id',               'INTEGER'),
            ('',   'title',            'TEXT'),
            ('FK', 'material_type_id', 'INTEGER'),
            ('',   'image',            'TEXT'),
            ('',   'price',            'REAL'),
            ('',   'quantity',         'INTEGER'),
            ('',   'min_quantity',     'INTEGER'),
            ('',   'package_quantity', 'INTEGER'),
            ('',   'unit',             'TEXT'),
            ('',   'description',      'TEXT'),
        ],
    },
    'supplier': {
        'pos': (9.0, 7.0),
        'attrs': [
            ('PK', 'id',             'INTEGER'),
            ('',   'name',           'TEXT'),
            ('',   'supplier_type',  'TEXT'),
            ('',   'inn',            'TEXT'),
            ('',   'quality_rating', 'INTEGER'),
            ('',   'start_date',     'TEXT'),
        ],
    },
    'material_supplier': {
        'pos': (7.0, 2.5),
        'attrs': [
            ('PK', 'id',          'INTEGER'),
            ('FK', 'material_id', 'INTEGER'),
            ('FK', 'supplier_id', 'INTEGER'),
        ],
    },
    'material_quantity_history': {
        'pos': (3.0, 2.5),
        'attrs': [
            ('PK', 'id',            'INTEGER'),
            ('FK', 'material_id',   'INTEGER'),
            ('',   'change_date',   'TEXT'),
            ('',   'change_amount', 'INTEGER'),
            ('',   'comment',       'TEXT'),
        ],
    },
}

# Связи: (from_table, to_table, label, cardinality_from, cardinality_to)
RELATIONS = [
    ('material', 'material_type',            'material_type_id → id', '* (N)', '1'),
    ('material_supplier', 'material',         'material_id → id',      '* (N)', '1'),
    ('material_supplier', 'supplier',         'supplier_id → id',      '* (N)', '1'),
    ('material_quantity_history', 'material', 'material_id → id',      '* (N)', '1'),
]

COL_HEADER = '#D32B39'
COL_PK     = '#FFF0A0'
COL_FK     = '#C8E6FF'
COL_ROW    = '#FFFFFF'
COL_BORDER = '#444444'


def _table_height(table_name: str) -> float:
    return 0.38 * (len(TABLES[table_name]['attrs']) + 1)


def _draw_table(ax: plt.Axes, name: str, info: dict) -> dict:
    """Рисует таблицу и возвращает словарь с позициями краёв для стрелок."""
    x, y = info['pos']
    attrs = info['attrs']
    row_h = 0.38
    col_w = 2.8
    header_h = 0.45

    # Заголовок таблицы
    ax.add_patch(mpatches.FancyBboxPatch(
        (x, y - header_h), col_w, header_h,
        boxstyle='round,pad=0.02',
        facecolor=COL_HEADER, edgecolor=COL_BORDER, linewidth=1.2, zorder=3,
    ))
    ax.text(x + col_w / 2, y - header_h / 2, name,
            ha='center', va='center', fontsize=8, fontweight='bold',
            color='white', zorder=4)

    # Строки атрибутов
    for i, (key, attr, dtype) in enumerate(attrs):
        ry = y - header_h - (i + 1) * row_h
        fc = COL_PK if key == 'PK' else (COL_FK if key == 'FK' else COL_ROW)
        ax.add_patch(mpatches.FancyBboxPatch(
            (x, ry), col_w, row_h,
            boxstyle='square,pad=0',
            facecolor=fc, edgecolor=COL_BORDER, linewidth=0.7, zorder=3,
        ))
        label = f'{key} ' if key else '    '
        ax.text(x + 0.07, ry + row_h / 2, f'{label}{attr}',
                ha='left', va='center', fontsize=6.5, zorder=4)
        ax.text(x + col_w - 0.07, ry + row_h / 2, dtype,
                ha='right', va='center', fontsize=6, color='#555555', zorder=4)

    total_h = header_h + len(attrs) * row_h
    return {
        'left':   x,
        'right':  x + col_w,
        'top':    y,
        'bottom': y - total_h,
        'mid_x':  x + col_w / 2,
        'mid_y':  y - total_h / 2,
    }


def _draw_relation(ax: plt.Axes, bounds: dict, src: str, dst: str,
                   label: str, card_src: str, card_dst: str) -> None:
    """Рисует стрелку-связь между таблицами."""
    sb = bounds[src]
    db_ = bounds[dst]

    # Выбираем ближайшие стороны
    sx = (sb['right'] + sb['left']) / 2
    sy = sb['bottom']
    dx = (db_['right'] + db_['left']) / 2
    dy = db_['top']

    # Если таблицы на одном уровне — соединяем сбоку
    if abs(sb['mid_y'] - db_['mid_y']) < 1.5:
        if sb['right'] < db_['left']:
            sx, sy = sb['right'], sb['mid_y']
            dx, dy = db_['left'], db_['mid_y']
        else:
            sx, sy = sb['left'], sb['mid_y']
            dx, dy = db_['right'], db_['mid_y']

    ax.annotate(
        '', xy=(dx, dy), xytext=(sx, sy),
        arrowprops=dict(
            arrowstyle='->', color='#333333', lw=1.2,
            connectionstyle='arc3,rad=0.0',
        ),
        zorder=2,
    )
    mx, my = (sx + dx) / 2, (sy + dy) / 2
    ax.text(mx + 0.05, my + 0.1, label,
            fontsize=5.5, color='#333333', zorder=5,
            bbox=dict(fc='white', ec='none', pad=1))
    ax.text(sx + 0.05, sy + 0.08, card_src, fontsize=5.5, color='#555')
    ax.text(dx + 0.05, dy + 0.08, card_dst, fontsize=5.5, color='#555')


def generate_erd(output_path: str = 'ERD_01.pdf') -> None:
    fig, ax = plt.subplots(figsize=(15, 10))
    ax.set_xlim(0, 13)
    ax.set_ylim(0, 10)
    ax.axis('off')
    fig.patch.set_facecolor('#F8F8F8')

    ax.text(6.5, 9.7, 'ER-диаграмма: Подсистема управления материалами',
            ha='center', va='top', fontsize=13, fontweight='bold', color='#222')
    ax.text(6.5, 9.35, 'Компания "Большая пачка"',
            ha='center', va='top', fontsize=9, color='#555')

    # Рисуем таблицы
    bounds = {}
    for name, info in TABLES.items():
        bounds[name] = _draw_table(ax, name, info)

    # Рисуем связи
    for src, dst, label, c_src, c_dst in RELATIONS:
        _draw_relation(ax, bounds, src, dst, label, c_src, c_dst)

    # Легенда
    legend_items = [
        mpatches.Patch(facecolor=COL_PK, edgecolor=COL_BORDER, label='PK — первичный ключ'),
        mpatches.Patch(facecolor=COL_FK, edgecolor=COL_BORDER, label='FK — внешний ключ'),
        mpatches.Patch(facecolor=COL_ROW, edgecolor=COL_BORDER, label='Обычный атрибут'),
    ]
    ax.legend(handles=legend_items, loc='lower left', fontsize=7,
              framealpha=0.9, title='Обозначения', title_fontsize=7)

    plt.tight_layout()
    plt.savefig(output_path, format='pdf', bbox_inches='tight', dpi=150)
    plt.close()
    print(f'ER-диаграмма сохранена: {output_path}')


if __name__ == '__main__':
    out = os.path.join(os.path.dirname(__file__), '..', 'ERD_01.pdf')
    generate_erd(out)
