"""
TC-05  Delete Password
───────────────────────
Verifies removing password entries from the vault.
"""
from tests.conftest import register_and_login, add_password


class TestDeletePassword:
    """Delete-password test suite."""

    def test_delete_password_success(self, client, db):
        """POST /password/<id>/delete removes the entry."""
        register_and_login(client)
        add_password(client, title='ToDelete')

        from app.models import Password
        pwd = Password.query.first()
        assert pwd is not None

        resp = client.post(f'/password/{pwd.id}/delete',
                           follow_redirects=True)
        assert resp.status_code == 200
        assert b'deleted successfully' in resp.data.lower() or b'Dashboard' in resp.data

        assert Password.query.count() == 0

    def test_delete_nonexistent_returns_404(self, client):
        """Deleting an ID that doesn't exist returns 404."""
        register_and_login(client)
        resp = client.post('/password/9999/delete')
        assert resp.status_code == 404

    def test_delete_other_users_password_denied(self, client, db):
        """A user cannot delete another user's password."""
        register_and_login(client)
        add_password(client, title='ProtectedEntry')
        from app.models import Password
        pwd_id = Password.query.first().id

        # Switch to a different user
        client.get('/logout')
        from tests.conftest import register_user, login_user
        register_user(client, username='badactor', email='bad@x.com',
                       password='BadActor1!')
        login_user(client, username='badactor', password='BadActor1!')

        resp = client.post(f'/password/{pwd_id}/delete',
                           follow_redirects=True)
        assert b'Access denied' in resp.data or b'Dashboard' in resp.data

        # Original entry still exists
        assert Password.query.count() == 1

    def test_delete_requires_post_method(self, client, db):
        """GET request to delete endpoint should return 405."""
        register_and_login(client)
        add_password(client, title='NoGet')
        from app.models import Password
        pwd = Password.query.first()

        resp = client.get(f'/password/{pwd.id}/delete')
        assert resp.status_code == 405
