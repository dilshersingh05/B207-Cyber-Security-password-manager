"""
TC-04  Edit Password
─────────────────────
Verifies updating existing password entries.
"""
from tests.conftest import register_and_login, add_password


class TestEditPassword:
    """Edit-password test suite."""

    def test_edit_page_loads(self, client, db):
        """GET /password/<id>/edit returns 200 for the owner."""
        register_and_login(client)
        add_password(client, title='EditMe')
        from app.models import Password
        pwd = Password.query.first()

        resp = client.get(f'/password/{pwd.id}/edit')
        assert resp.status_code == 200
        assert b'EditMe' in resp.data or b'Edit' in resp.data

    def test_edit_password_success(self, client, db):
        """Valid PUT updates the title and re-encrypts credentials."""
        register_and_login(client)
        add_password(client, title='OldTitle', username='old_user',
                     password='old_pass')

        from app.models import Password
        pwd = Password.query.first()
        old_enc_user = pwd.username_encrypted

        resp = client.post(f'/password/{pwd.id}/edit', data={
            'title': 'NewTitle',
            'username': 'new_user',
            'password': 'new_pass',
            'url': 'https://new.com',
            'notes': 'updated note',
            'category': 'social',
        }, follow_redirects=True)

        assert resp.status_code == 200

        # Refresh from DB
        db.session.expire_all()
        pwd = Password.query.first()
        assert pwd.title == 'NewTitle'
        assert pwd.category == 'social'
        # Re-encrypted value should differ
        assert pwd.username_encrypted != old_enc_user

    def test_edit_other_users_password_denied(self, client, db):
        """A user cannot edit another user's password (access denied)."""
        register_and_login(client)
        add_password(client, title='OwnerEntry')
        from app.models import Password
        pwd_id = Password.query.first().id

        # Logout and register + login as a different user
        client.get('/logout')
        from tests.conftest import register_user, login_user
        register_user(client, username='attacker', email='attacker@x.com',
                       password='Attack3r!!')
        login_user(client, username='attacker', password='Attack3r!!')

        resp = client.post(f'/password/{pwd_id}/edit', data={
            'title': 'Hacked',
            'username': 'hacked',
            'password': 'hacked',
            'category': 'general',
        }, follow_redirects=True)

        # Should see access denied OR a redirect away from the edit
        assert b'Access denied' in resp.data or b'Dashboard' in resp.data
