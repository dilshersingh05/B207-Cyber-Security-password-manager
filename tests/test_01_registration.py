"""
TC-01  User Registration
─────────────────────────
Verifies the full registration workflow including validation rules.
"""
from tests.conftest import register_user, TEST_USER


class TestRegistration:
    """Registration test suite."""

    def test_register_page_loads(self, client):
        """GET /register returns 200 and shows the registration form."""
        resp = client.get('/register')
        assert resp.status_code == 200
        assert b'Create Account' in resp.data or b'Register' in resp.data

    def test_successful_registration(self, client, db):
        """A valid POST creates a new user and redirects to login."""
        resp = register_user(client)
        assert resp.status_code == 200
        # Should redirect to login page with success flash
        assert b'Registration successful' in resp.data or b'Login' in resp.data

        # Verify user exists in the database
        from app.models import User
        user = User.query.filter_by(username=TEST_USER['username']).first()
        assert user is not None
        assert user.email == TEST_USER['email']

    def test_duplicate_username_rejected(self, client):
        """Registering with an existing username is rejected."""
        register_user(client)
        resp = register_user(client, email='other@example.com')
        assert b'Username already taken' in resp.data

    def test_duplicate_email_rejected(self, client):
        """Registering with an existing email is rejected."""
        register_user(client)
        resp = register_user(client, username='another_user')
        assert b'Email already registered' in resp.data

    def test_short_password_rejected(self, client):
        """Passwords shorter than 8 characters are rejected."""
        resp = register_user(client, password='Short1!', confirm='Short1!')
        assert resp.status_code == 200
        # Should stay on register page (not redirect to login)
        assert b'Create Account' in resp.data or b'Register' in resp.data

    def test_mismatched_passwords_rejected(self, client):
        """Confirm password must match password."""
        resp = register_user(client, password='Str0ngP@ss1!',
                              confirm='DifferentPass1!')
        assert resp.status_code == 200
        assert b'Create Account' in resp.data or b'Register' in resp.data

    def test_password_is_hashed_in_db(self, client, db):
        """Stored password_hash is NOT the plaintext password."""
        register_user(client)
        from app.models import User
        user = User.query.filter_by(username=TEST_USER['username']).first()
        assert user.password_hash != TEST_USER['password']
        assert len(user.password_hash) > 30  # bcrypt hashes are long

    def test_encryption_key_created_on_register(self, client, db):
        """Registration creates an EncryptionKey row for the user."""
        register_user(client)
        from app.models import User
        user = User.query.filter_by(username=TEST_USER['username']).first()
        assert user.encryption_key is not None
        assert user.encryption_key.encrypted_key != ''
        assert user.encryption_key.salt != ''
