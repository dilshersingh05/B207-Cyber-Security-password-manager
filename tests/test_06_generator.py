"""
TC-06  Password Generator
──────────────────────────
Verifies the password-generation API and strength checker.
"""
import json
from tests.conftest import register_and_login


class TestGenerator:
    """Password generator test suite."""

    def test_generator_page_loads(self, client):
        """GET /generator returns 200 after login."""
        register_and_login(client)
        resp = client.get('/generator')
        assert resp.status_code == 200
        assert b'Generator' in resp.data or b'Generate' in resp.data

    def test_api_generate_default(self, client):
        """POST /api/generate with defaults returns a password."""
        register_and_login(client)
        resp = client.post('/api/generate',
                           data=json.dumps({'length': 16}),
                           content_type='application/json')
        assert resp.status_code == 200
        data = resp.get_json()
        assert 'password' in data
        assert len(data['password']) == 16
        assert 'strength' in data
        assert 'color' in data

    def test_api_generate_custom_length(self, client):
        """Requested length is respected."""
        register_and_login(client)
        for length in (8, 24, 32):
            resp = client.post('/api/generate',
                               data=json.dumps({'length': length}),
                               content_type='application/json')
            data = resp.get_json()
            assert len(data['password']) == length

    def test_api_generate_only_digits(self, client):
        """Selecting only digits produces a digit-only password."""
        register_and_login(client)
        resp = client.post('/api/generate',
                           data=json.dumps({
                               'length': 20,
                               'use_upper': False,
                               'use_lower': False,
                               'use_digits': True,
                               'use_symbols': False,
                           }),
                           content_type='application/json')
        data = resp.get_json()
        assert data['password'].isdigit()

    def test_api_generate_excludes_ambiguous(self, client):
        """exclude_ambiguous removes 0, O, 1, l, I."""
        register_and_login(client)
        # Generate many to be statistically confident
        for _ in range(10):
            resp = client.post('/api/generate',
                               data=json.dumps({
                                   'length': 50,
                                   'exclude_ambiguous': True,
                               }),
                               content_type='application/json')
            pw = resp.get_json()['password']
            for ch in '0O1lI':
                assert ch not in pw

    def test_strength_checker_weak(self, client):
        """A very short password is rated 'weak'."""
        from app.generator.routes import check_password_strength
        strength, color = check_password_strength('abc')
        assert strength == 'weak'

    def test_strength_checker_strong(self, client):
        """A long mixed password is rated 'strong' or 'very strong'."""
        from app.generator.routes import check_password_strength
        strength, _ = check_password_strength('Str0ng!Pa$$w0rd')
        assert strength in ('strong', 'very strong')

    def test_generator_requires_login(self, client):
        """GET /generator without login redirects to /login."""
        resp = client.get('/generator', follow_redirects=True)
        assert b'Login' in resp.data or b'login' in resp.data
