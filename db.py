import os
from datetime import datetime, date
from decimal import Decimal
import psycopg2
from dotenv import load_dotenv

load_dotenv()

IntegrityError = psycopg2.IntegrityError


def _convert_value(val):
    """Normalise les types PostgreSQL pour préserver la compatibilité exacte avec l'application."""
    if isinstance(val, datetime):
        return val.strftime('%Y-%m-%d %H:%M:%S')
    if isinstance(val, date):
        return val.strftime('%Y-%m-%d')
    if isinstance(val, Decimal):
        return float(val)
    return val


class PgRow:
    """Ligne compatible sqlite3.Row : accès par clé (row['col']), index (row[0]), dict(row) et .keys()."""
    __slots__ = ('_columns', '_values', '_map')

    def __init__(self, columns, values):
        self._columns = tuple(columns)
        converted = tuple(_convert_value(v) for v in values)
        self._values = converted
        self._map = dict(zip(self._columns, converted))

    def __getitem__(self, key):
        if isinstance(key, (int, slice)):
            return self._values[key]
        return self._map[key]

    def get(self, key, default=None):
        return self._map.get(key, default)

    def keys(self):
        return self._columns

    def values(self):
        return self._values

    def items(self):
        return zip(self._columns, self._values)

    def __iter__(self):
        return iter(self._values)

    def __len__(self):
        return len(self._values)

    def __contains__(self, item):
        return item in self._map

    def __repr__(self):
        return f"PgRow({self._map!r})"


class PgCursor:
    def __init__(self, raw_cursor):
        self._cur = raw_cursor
        self.lastrowid = None

    def execute(self, sql, params=None):
        if params is None:
            self._cur.execute(sql)
        else:
            self._cur.execute(sql, params)
        return self

    def executemany(self, sql, seq_of_params):
        self._cur.executemany(sql, seq_of_params)
        return self

    def fetchone(self):
        row = self._cur.fetchone()
        if row is None:
            return None
        cols = [d.name for d in self._cur.description]
        return PgRow(cols, row)

    def fetchall(self):
        rows = self._cur.fetchall()
        if not rows or not self._cur.description:
            return []
        cols = [d.name for d in self._cur.description]
        return [PgRow(cols, r) for r in rows]

    @property
    def rowcount(self):
        return self._cur.rowcount

    @property
    def description(self):
        return self._cur.description

    def close(self):
        self._cur.close()


class PgConnection:
    def __init__(self, raw_conn):
        self._conn = raw_conn

    def cursor(self):
        return PgCursor(self._conn.cursor())

    def execute(self, sql, params=None):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def get_db_connection():
    database_url = os.getenv("DATABASE_URL")
    if database_url:
        raw_conn = psycopg2.connect(database_url)
    else:
        raw_conn = psycopg2.connect(
            host=os.getenv("PGHOST", "127.0.0.1"),
            port=int(os.getenv("PGPORT", "5432")),
            dbname=os.getenv("PGDATABASE", "malamia_db"),
            user=os.getenv("PGUSER", "postgres"),
            password=os.getenv("PGPASSWORD", "12345678"),
        )
    return PgConnection(raw_conn)
