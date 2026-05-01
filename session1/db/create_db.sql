-- Скрипт создания базы данных для подсистемы управления материалами
-- Компания "Большая пачка"
-- Обязательно выполнять с включёнными внешними ключами: PRAGMA foreign_keys = ON;

PRAGMA foreign_keys = ON;

-- Таблица типов материалов
CREATE TABLE IF NOT EXISTS material_type (
    id   INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT    NOT NULL UNIQUE
);

-- Таблица поставщиков
CREATE TABLE IF NOT EXISTS supplier (
    id             INTEGER PRIMARY KEY AUTOINCREMENT,
    name           TEXT    NOT NULL,
    supplier_type  TEXT,
    inn            TEXT,
    quality_rating INTEGER,
    start_date     TEXT
);

-- Таблица материалов
CREATE TABLE IF NOT EXISTS material (
    id               INTEGER PRIMARY KEY AUTOINCREMENT,
    title            TEXT    NOT NULL,
    material_type_id INTEGER NOT NULL,
    image            TEXT,
    price            REAL    NOT NULL DEFAULT 0.0,
    quantity         INTEGER NOT NULL DEFAULT 0,
    min_quantity     INTEGER NOT NULL DEFAULT 0,
    package_quantity INTEGER NOT NULL DEFAULT 1,
    unit             TEXT,
    description      TEXT,
    FOREIGN KEY (material_type_id)
        REFERENCES material_type(id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

-- Таблица связи материал–поставщик (многие ко многим)
CREATE TABLE IF NOT EXISTS material_supplier (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id INTEGER NOT NULL,
    supplier_id INTEGER NOT NULL,
    UNIQUE (material_id, supplier_id),
    FOREIGN KEY (material_id)
        REFERENCES material(id)
        ON DELETE CASCADE,
    FOREIGN KEY (supplier_id)
        REFERENCES supplier(id)
        ON DELETE CASCADE
);

-- История изменений количества материала на складе
CREATE TABLE IF NOT EXISTS material_quantity_history (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    material_id   INTEGER NOT NULL,
    change_date   TEXT    NOT NULL,
    change_amount INTEGER NOT NULL,
    comment       TEXT,
    FOREIGN KEY (material_id)
        REFERENCES material(id)
        ON DELETE CASCADE
);
