#conftest.py
#Shared pytest fixtures used by every test file in the tests folder.
#The database functions are replaced with fake versions so the tests run
#quickly and do not change the real PostgreSQL data.

import pytest
#import the Flask app object and the routes module from the app package
from app import app as flask_app
from app import routes


#create a Flask app set up for testing
@pytest.fixture
def app():
    flask_app.config.update(
        TESTING=True,
        #turn off CSRF tokens so the tests can post forms directly
        WTF_CSRF_ENABLED=False,
        SECRET_KEY='test-secret-key'
    )
    yield flask_app


#create a test client - a fake browser that can visit the routes
@pytest.fixture
def client(app):
    return app.test_client()


#class that pretends to be the database
class FakeDB:
    def __init__(self):
        #rows to return for SELECT queries, matched by a word in the SQL
        self.results = {}
        #every INSERT/UPDATE/DELETE that the route runs is saved here
        self.executed = []

    #fake version of app.db.query
    def query(self, sql, params=None):
        for keyword, rows in self.results.items():
            if keyword in sql:
                return rows
        return []

    #fake version of app.db.execute
    def execute(self, sql, params=None):
        self.executed.append((sql, params))


#replace the real database functions in routes.py with the fake ones
@pytest.fixture
def fake_db(monkeypatch):
    db = FakeDB()
    monkeypatch.setattr(routes, 'query', db.query)
    monkeypatch.setattr(routes, 'execute', db.execute)
    return db


#sign a user in by writing straight into the session
@pytest.fixture
def logged_in_client(client):
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['first_name'] = 'Maeve'
    return client
