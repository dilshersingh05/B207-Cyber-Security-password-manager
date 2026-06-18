"""
TC-08  SQL Injection Prevention
─────────────────────────────────
Verifies that the application is resistant to SQL injection attacks
by using parameterised queries (SQLAlchemy ORM).

Example attacks tested:
  ' OR '1'='1
  " OR ""="
  ' OR 1=1 --
  '; DROP TABLE user; --
"""
from tests.conftest import register_user, login_user


SQL_INJECTION_PAYLOADS = [
    "' OR '1'='1",
    "' OR '1'='1' --",
    "' OR '1'='1' /*",
    '" OR ""="',
    "' OR 1=1 --",
    "admin' --",
    "'; DROP TABLE user; --",
    "1; DROP TABLE password; --",
    "' UNION SELECT * FROM user --",
    "' AND 1=1 --",
]


class TestSQLInjection:
    """SQL-injection prevention test suite."""

    def test_login_sqli_username(self, client):
        """SQL injection payloads in the username field must fail login."""
        # Register a real user first so the DB isn't empty
        register_user(client)

        for payload in SQL_INJECTION_PAYLOADS:
            resp = login_user(client, username=payload, password='anything')
            # The response should NOT grant access (no dashboard)
            page = resp.data.lower()
            # "my credentials" is unique to the dashboard page
            assert b'my credentials' not in page, (
                f"SQLi payload bypassed login: {payload}"
            )
            # The "Add Password" button only appears on the dashboard
            assert b'add password' not in page, (
                f"SQLi payload bypassed login: {payload}"
            )

    def test_login_sqli_password(self, client):
        """SQL injection payloads in the password field must fail login."""
        register_user(client)

        for payload in SQL_INJECTION_PAYLOADS:
            resp = login_user(client, password=payload)
            page = resp.data.lower()
            assert b'my credentials' not in page, (
                f"SQLi payload bypassed login via password: {payload}"
            )

    def test_register_sqli_username(self, client, db):
        """SQL injection in registration username should be stored as
        literal text (not executed)."""
        payload = "'; DROP TABLE user; --"
        resp = register_user(client, username=payload,
                              email='sqli@test.com',
                              password='SafePass1!',
                              confirm='SafePass1!')
        # The application should either reject or safely store it
        # The user table must still exist
        from app.models import User
        users = User.query.all()
        assert isinstance(users, list)  # table still exists

    def test_add_password_sqli_title(self, client, db):
        """SQL injection in password title field is stored literally."""
        from tests.conftest import register_and_login, add_password
        register_and_login(client)
        payload = "'; DROP TABLE password; --"
        add_password(client, title=payload)

        from app.models import Password
        pwd = Password.query.first()
        assert pwd is not None
        assert pwd.title == payload  # stored as literal text

    def test_classic_or_1_equals_1_fails(self, client):
        """
        The classic attack:  ' OR '1'='1
        Demonstrates that this payload does NOT bypass authentication.
        """
        register_user(client)
        resp = login_user(client, username="' OR '1'='1",
                           password="' OR '1'='1")
        page = resp.data.lower()
        assert b'dashboard' not in page
        assert b'invalid' in page or b'login' in page
