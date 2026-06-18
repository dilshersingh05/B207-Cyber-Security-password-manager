"""
TC-02  User Login
──────────────────
Verifies login with valid / invalid credentials and session handling.
"""
from tests.conftest import register_user, login_user, TEST_USER


class TestLogin:
    """Login test suite."""

    def test_login_page_loads(self, client):
        """GET /login returns 200 and shows the login form."""
        resp = client.get('/login')
        assert resp.status_code == 200
        assert b'Welcome Back' in resp.data or b'Login' in resp.data

    def test_successful_login(self, client):
        """Valid credentials redirect to the dashboard."""
        register_user(client)
        resp = login_user(client)
        assert resp.status_code == 200
        # After login should see dashboard content
        assert b'Dashboard' in resp.data or b'Password Vault' in resp.data or b'dashboard' in resp.data.lower()

    def test_login_with_email(self, client):
        """Users can login using their email address."""
        register_user(client)
        resp = login_user(client, username=TEST_USER['email'])
        assert resp.status_code == 200
        assert b'Dashboard' in resp.data or b'dashboard' in resp.data.lower()

    def test_wrong_password_rejected(self, client):
        """Incorrect password shows error, stays on login page."""
        register_user(client)
        resp = login_user(client, password='WrongPassword123!')
        assert b'Invalid' in resp.data or b'invalid' in resp.data

    def test_nonexistent_user_rejected(self, client):
        """Login with a non-existent username fails."""
        resp = login_user(client, username='ghost_user',
                           password='irrelevant')
        assert b'Invalid' in resp.data or b'invalid' in resp.data

    def test_logout(self, client):
        """GET /logout clears the session and redirects to login."""
        register_user(client)
        login_user(client)
        resp = client.get('/logout', follow_redirects=True)
        assert resp.status_code == 200
        assert b'logged out' in resp.data.lower() or b'Login' in resp.data

    def test_protected_route_requires_login(self, client):
        """Accessing /passwords/ without login redirects to /login."""
        resp = client.get('/', follow_redirects=True)
        assert b'Login' in resp.data or b'login' in resp.data
