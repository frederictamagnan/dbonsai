"""Jeu de démonstration éphémère, sans base externe."""
import json
import sqlite3
from pathlib import Path
import pandas as pd
from dbonsai import sample

config = json.loads(Path(__file__).with_name("customers.json").read_text())
db = sqlite3.connect(":memory:")
try:
    db.executescript("""
CREATE TABLE customers(id INTEGER, zone TEXT, name TEXT);
INSERT INTO customers VALUES(1,'FR','O''Brien'),(2,'BE','Zoé'),(3,NULL,'Test');
CREATE TABLE orders(customer INTEGER, area TEXT, id INTEGER);
INSERT INTO orders VALUES(1,'FR',10),(1,'FR',11),(2,'BE',12),(2,'FR',13);
CREATE TABLE lines(order_id INTEGER);
INSERT INTO lines VALUES(10),(10),(12);
""")
    db.execute("PRAGMA query_only=ON")
    frames = sample(lambda sql: pd.read_sql_query(sql, db), config, dialect="sqlite")
    for table, frame in frames.items():
        print(table, len(frame))
finally:
    db.close()
