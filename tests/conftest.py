"""
Shared fixtures for all test modules.
Creates a fresh in-memory SQLite database for each test function
so tests are fully isolated.
"""
import os
import sys
import pytest

# Ensure the project root is importable
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))


class TestConfig:
    """Configuration for testing - uses in-memory SQLite."""
    TESTING = True
    SECRET_KEY = 'test-secret-key-do-not-use-in-production'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = False


@pytest.fixture(autouse=True)
def app():
    """Create a new app instance with a fresh in-memory database
    for each test function."""
    from app import create_app, db as _db

    application = create_app(config_class=TestConfig)

    with application.app_context():
        _db.create_all()
        yield application
        _db.session.remove()
        _db.drop_all()


@pytest.fixture()
def client(app):
    """A Flask test client."""
    return app.test_client()


@pytest.fixture()
def db(app):
    """Expose the database session for direct queries."""
    from app import db as _db
    return _db


# ─── Helper utilities ───────────────────────────────────────────────
TEST_USER = {
    'username': 'testuser_auto',
    'email': 'testuser_auto@example.com',
    'password': 'Str0ngP@ssw0rd!',
}


def register_user(client, username=None, email=None, password=None,
                   confirm=None):
    """POST to /register and return the response."""
    data = {
        'username': username or TEST_USER['username'],
        'email': email or TEST_USER['email'],
        'password': password or TEST_USER['password'],
        'confirm_password': confirm or password or TEST_USER['password'],
    }
    return client.post('/register', data=data, follow_redirects=True)


def login_user(client, username=None, password=None):
    """POST to /login and return the response."""
    data = {
        'username': username or TEST_USER['username'],
        'password': password or TEST_USER['password'],
    }
    return client.post('/login', data=data, follow_redirects=True)


def register_and_login(client):
    """Convenience: register then login; return login response."""
    register_user(client)
    return login_user(client)


def add_password(client, title='GitHub', username='devuser',
                 password='s3cret!', url='https://github.com',
                 notes='My GitHub account', category='work'):
    """POST to /add and return the response."""
    data = {
        'title': title,
        'username': username,
        'password': password,
        'url': url,
        'notes': notes,
        'category': category,
    }
    return client.post('/add', data=data, follow_redirects=True)
