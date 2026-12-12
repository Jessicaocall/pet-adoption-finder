#test_database.py
#tests the database scripts - skipped if no database is running

import pytest
from config import Config

psycopg2 = pytest.importorskip('psycopg2')


#connect or skip
@pytest.fixture
def cur():
    try:
        conn = psycopg2.connect(host=Config.DB_HOST, port=Config.DB_PORT, user=Config.DB_USER,
                                password=Config.DB_PASSWORD, dbname=Config.DB_NAME,
                                connect_timeout=3)
    except Exception:
        pytest.skip('PostgreSQL database is not available')
    cursor = conn.cursor()
    yield cursor
    cursor.close()
    conn.close()


#test all five tables were created
def test_tables_exist(cur):
    cur.execute("SELECT table_name FROM information_schema.tables WHERE table_schema = 'public'")
    tables = {row[0] for row in cur.fetchall()}
    assert {'shelters', 'users', 'animals', 'favourites', 'enquiries'} <= tables


#test the foreign keys
def test_foreign_keys_exist(cur):
    cur.execute("SELECT COUNT(*) FROM information_schema.table_constraints "
                "WHERE constraint_type = 'FOREIGN KEY' AND table_schema = 'public'")
    assert cur.fetchone()[0] == 6


#test every table has data
def test_tables_populated(cur):
    for table in ['shelters', 'users', 'animals', 'favourites', 'enquiries']:
        cur.execute('SELECT COUNT(*) FROM ' + table)
        assert cur.fetchone()[0] > 0, table + ' is empty'


#test passwords are hashed
def test_passwords_are_hashed(cur):
    cur.execute('SELECT password_hash FROM users')
    for (password_hash,) in cur.fetchall():
        assert password_hash != 'Password123!'
        assert password_hash.startswith(('scrypt:', 'pbkdf2:'))
