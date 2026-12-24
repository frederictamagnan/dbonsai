"""Exemple autonome sur un fichier temporaire privé."""
import json
import sqlite3
from pathlib import Path
from tempfile import TemporaryDirectory
from dbonsai import LocalDB, open_sqlite

config = json.loads(Path(__file__).with_name("customers.json").read_text())
with TemporaryDirectory() as folder:
    path = Path(folder) / "demo.sqlite"
    conn = sqlite3.connect(path)
    conn.executescript("""
        CREATE TABLE customers(id INTEGER, zone TEXT, name TEXT);
        INSERT INTO customers VALUES(1,'FR','Alice'),(2,'BE','Zoé');
        CREATE TABLE orders(customer INTEGER, area TEXT, id INTEGER);
        INSERT INTO orders VALUES(1,'FR',10),(1,'FR',11),(2,'BE',12);
        CREATE TABLE lines(order_id INTEGER);
        INSERT INTO lines VALUES(10),(10),(12);
    """)
    conn.close()
    with open_sqlite(path) as src:
        print(src.schema())
        print(src.query("SELECT COUNT(*) AS n FROM customers"))
        dfs = src.sample(config)

# Le fichier et la connexion ne sont plus disponibles ici.
db = LocalDB(dfs, config)
print(db.schema(), db.relationships())
print(db.query("""
    SELECT c.name, COUNT(*) AS n
    FROM customers AS c JOIN orders AS o
    ON c.id = o.customer AND c.zone = o.area
    GROUP BY c.name ORDER BY c.name
"""))
