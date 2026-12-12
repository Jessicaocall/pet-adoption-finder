#conftest.py
#shared test setup - uses a fake database

import pytest
#import the app and routes
from app import app as flask_app
from app import routes


#test app
@pytest.fixture
def app():
    flask_app.config.update(
        TESTING=True,
        #turn off CSRF for tests
        WTF_CSRF_ENABLED=False,
        SECRET_KEY='test-secret-key'
    )
    yield flask_app


#test client
@pytest.fixture
def client(app):
    return app.test_client()


#fake database
class FakeDB:
    def __init__(self):
        #rows to return
        self.results = {}
        #saved changes
        self.executed = []

    #fake query
    def query(self, sql, params=None):
        for keyword, rows in self.results.items():
            if keyword in sql:
                return rows
        return []

    #fake execute
    def execute(self, sql, params=None):
        self.executed.append((sql, params))


#use the fake database
@pytest.fixture
def fake_db(monkeypatch):
    db = FakeDB()
    monkeypatch.setattr(routes, 'query', db.query)
    monkeypatch.setattr(routes, 'execute', db.execute)
    return db


#signed-in user
@pytest.fixture
def logged_in_client(client):
    with client.session_transaction() as sess:
        sess['user_id'] = 1
        sess['first_name'] = 'Maeve'
    return client
