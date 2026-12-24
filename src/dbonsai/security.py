"""Contrôles réservés aux requêtes produites par ce paquet."""
import re
from datetime import date, time
from decimal import Decimal
from numbers import Integral, Real
from uuid import UUID

_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]{0,127}")
_TOKEN = re.compile(r"'(?:''|[^'])*'|\[[A-Za-z_]\w*\]|\x22[A-Za-z_]\w*\x22")
_BLOCK = re.compile(
    r"[';\"\[\]]|--|/\*|\*/|\b(INSERT|DELETE|UPDATE|DROP|CREATE|INTO|ALTER|"
    r"EXECUTE|EXEC|MERGE|TRUNCATE|CALL|COPY|ATTACH|DETACH|PRAGMA|GRANT|REVOKE)\b", re.I
)

def name(s):
    if type(s) is not str or not _NAME.fullmatch(s):
        raise ValueError(f"Identifiant refusé : {s!r}")
    return s

def positive(n):
    if type(n) is not int or not 0 < n < 2**31:
        raise ValueError(f"Entier positif attendu : {n!r}")
    return n

def literal(v, dialect):
    if isinstance(v, Integral):
        return str(int(v))
    if isinstance(v, Decimal) and v.is_finite():
        return format(v, "f")
    if isinstance(v, Real) and abs(v) < 2**53 and float(v).is_integer():
        return str(int(v))
    if isinstance(v, (date, time)):
        v = v.isoformat()
    if isinstance(v, UUID):
        v = str(v)
    if type(v) is bytes:
        h = v.hex()
        return {"mssql": "0x" + h, "sqlite": f"X'{h}'",
                "postgres": f"decode('{h}', 'hex')"}[dialect]
    if type(v) is not str or "\x00" in v:
        raise ValueError(f"Valeur non prise en charge : {type(v)}")
    if dialect == "postgres":
        v = v.replace("\\", "\\\\")
    prefix = {"mssql": "N", "postgres": "E", "sqlite": ""}[dialect]
    return prefix + "'" + v.replace("'", "''") + "'"

def checked(sql):
    """Garde-fou lexical interne, insuffisant pour du SQL externe."""
    skeleton = _TOKEN.sub(" ", sql)
    if not re.match(r"^\s*SELECT\b", skeleton, re.I) or _BLOCK.search(skeleton):
        raise ValueError("Requête inattendue")
    return sql
