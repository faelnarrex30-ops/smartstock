-- SmartStock: Go-Mart Inventory Management System
-- Database schema (SQLite)
-- Tables follow the data entities in SRS v1.1 Section 6.1:
-- User, Category, Product, StockTransaction

DROP TABLE IF EXISTS stock_transaction;
DROP TABLE IF EXISTS product;
DROP TABLE IF EXISTS category;
DROP TABLE IF EXISTS user;

CREATE TABLE user (
    user_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    full_name     TEXT    NOT NULL,
    password_hash TEXT    NOT NULL,
    role          TEXT    NOT NULL CHECK (role IN ('OWNER', 'STAFF')),
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at    TEXT    NOT NULL
);

CREATE TABLE category (
    category_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name        TEXT    NOT NULL UNIQUE COLLATE NOCASE
);

CREATE TABLE product (
    product_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    category_id   INTEGER NOT NULL REFERENCES category (category_id),
    quantity      INTEGER NOT NULL DEFAULT 0 CHECK (quantity >= 0),
    reorder_level INTEGER NOT NULL DEFAULT 5 CHECK (reorder_level >= 0),
    created_at    TEXT    NOT NULL
);

-- Every change in quantity is saved here (BR-004, FR-008).
-- Rows are only inserted, never updated or deleted by the app.
CREATE TABLE stock_transaction (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id     INTEGER NOT NULL REFERENCES product (product_id),
    type           TEXT    NOT NULL CHECK (type IN ('IN', 'OUT')),
    quantity       INTEGER NOT NULL CHECK (quantity > 0),
    balance_after  INTEGER NOT NULL CHECK (balance_after >= 0),
    remarks        TEXT,
    user_id        INTEGER NOT NULL REFERENCES user (user_id),
    created_at     TEXT    NOT NULL
);

CREATE INDEX idx_product_category ON product (category_id);
CREATE INDEX idx_transaction_product ON stock_transaction (product_id);
CREATE INDEX idx_transaction_date ON stock_transaction (created_at);
