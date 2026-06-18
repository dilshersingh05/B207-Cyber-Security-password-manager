"""
TC-03  Add Password
────────────────────
Verifies creating new password entries in the vault.
"""
from tests.conftest import register_and_login, add_password


class TestAddPassword:
    """Add-password test suite."""

    def test_add_page_loads(self, client):
        """GET /add returns 200 after login."""
        register_and_login(client)
        resp = client.get('/add')
        assert resp.status_code == 200
        assert b'Add' in resp.data or b'Save Password' in resp.data

    def test_add_password_success(self, client, db):
        """Valid submission creates a Password row and redirects."""
        register_and_login(client)
        resp = add_password(client)
        assert resp.status_code == 200
        assert b'added successfully' in resp.data.lower() or b'Dashboard' in resp.data

        from app.models import Password
        passwords = Password.query.all()
        assert len(passwords) == 1
        assert passwords[0].title == 'GitHub'

    def test_add_multiple_passwords(self, client, db):
        """Multiple passwords can be added for the same user."""
        register_and_login(client)
        add_password(client, title='GitHub')
        add_password(client, title='Gmail', category='email',
                     url='https://mail.google.com')
        add_password(client, title='Bank', category='banking',
                     url='https://bank.com')

        from app.models import Password
        assert Password.query.count() == 3

    def test_add_password_without_login_redirects(self, client):
        """POST /add without login redirects to login page."""
        resp = client.post('/add', data={
            'title': 'Test',
            'username': 'user',
            'password': 'pass',
            'category': 'general',
        }, follow_redirects=True)
        assert b'Login' in resp.data or b'login' in resp.data

    def test_stored_credentials_are_encrypted(self, client, db):
        """username_encrypted and password_encrypted are NOT plaintext."""
        register_and_login(client)
        add_password(client, username='myplainuser', password='myplainpass')

        from app.models import Password
        pwd = Password.query.first()
        assert pwd.username_encrypted != 'myplainuser'
        assert pwd.password_encrypted != 'myplainpass'
        # Fernet tokens are base64 and start with 'gAAAAA'
        assert pwd.username_encrypted.startswith('gAAAAA')
        assert pwd.password_encrypted.startswith('gAAAAA')
