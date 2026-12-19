"""Transactional DB adapter: PostgreSQL production, SQLite isolated demo/tests."""
import os
import sqlite3
from contextlib import contextmanager

DDL = [
"""CREATE TABLE IF NOT EXISTS suppliers (id TEXT PRIMARY KEY, name TEXT NOT NULL, lead_days INTEGER NOT NULL CHECK(lead_days>0))""",
"""CREATE TABLE IF NOT EXISTS inventory (sku TEXT PRIMARY KEY, name TEXT NOT NULL, supplier_id TEXT NOT NULL REFERENCES suppliers(id), on_hand INTEGER NOT NULL CHECK(on_hand>=0))""",
"""CREATE TABLE IF NOT EXISTS sales (sku TEXT REFERENCES inventory(sku), day TEXT, qty INTEGER NOT NULL CHECK(qty>=0), PRIMARY KEY(sku,day))""",
"""CREATE TABLE IF NOT EXISTS po (id TEXT PRIMARY KEY, sku TEXT NOT NULL REFERENCES inventory(sku), qty INTEGER NOT NULL CHECK(qty>0), due TEXT NOT NULL, received TEXT, status TEXT NOT NULL)""",
"""CREATE TABLE IF NOT EXISTS alerts (id TEXT PRIMARY KEY, kind TEXT NOT NULL, detail TEXT NOT NULL, created TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'pending')""",
"""CREATE TABLE IF NOT EXISTS reports (id TEXT PRIMARY KEY, created TEXT NOT NULL, mode TEXT NOT NULL, content TEXT NOT NULL)""",
]

def execute(db, sql, args=()):
    if os.getenv("PGHOST"):
        sql = sql.replace("?", "%s")
    return db.execute(sql, args)

@contextmanager
def transaction():
    if os.getenv("PGHOST"):
        import psycopg
        from psycopg.rows import dict_row
        db = psycopg.connect(row_factory=dict_row)
    else:
        db = sqlite3.connect(os.getenv("SQLITE_PATH", "supply.db"), timeout=20)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        db.execute("BEGIN IMMEDIATE")
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

def rows(db, sql, args=()):
    return [dict(row) for row in execute(db,sql,args).fetchall()]

def initialize():
    with transaction() as db:
        for query in DDL: execute(db, query)
