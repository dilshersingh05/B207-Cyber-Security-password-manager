"""
TC-07  Encryption Verification
────────────────────────────────
Verifies that Fernet encryption, key derivation, and data
round-tripping work correctly.
"""
import base64
from app.encryption.crypto import EncryptionManager


class TestEncryption:
    """Encryption / decryption test suite."""

    def setup_method(self):
        self.em = EncryptionManager()

    # ── Fernet key generation ────────────────────────────────────────
    def test_generate_fernet_key_returns_bytes(self):
        key = self.em.generate_fernet_key()
        assert isinstance(key, bytes)
        assert len(key) == 44  # base64-encoded 32-byte key

    def test_generated_keys_are_unique(self):
        keys = {self.em.generate_fernet_key() for _ in range(50)}
        assert len(keys) == 50  # all distinct

    # ── Key derivation from password (PBKDF2) ───────────────────────
    def test_derive_key_deterministic_with_same_salt(self):
        salt = b'fixed_salt_16byt'
        key1, _ = self.em.derive_key_from_password('mypassword', salt)
        key2, _ = self.em.derive_key_from_password('mypassword', salt)
        assert key1 == key2

    def test_derive_key_different_with_different_salt(self):
        key1, salt1 = self.em.derive_key_from_password('password')
        key2, salt2 = self.em.derive_key_from_password('password')
        assert salt1 != salt2  # random salts
        assert key1 != key2    # therefore different derived keys

    # ── Encrypt / decrypt the Fernet master key ─────────────────────
    def test_encrypt_decrypt_fernet_key_roundtrip(self):
        fernet_key = self.em.generate_fernet_key()
        encrypted, salt_b64 = self.em.encrypt_fernet_key(fernet_key, 'master')
        decrypted = self.em.decrypt_fernet_key(encrypted, 'master', salt_b64)
        assert decrypted == fernet_key

    def test_wrong_password_cannot_decrypt_fernet_key(self):
        fernet_key = self.em.generate_fernet_key()
        encrypted, salt_b64 = self.em.encrypt_fernet_key(fernet_key, 'right')
        import pytest
        with pytest.raises(Exception):
            self.em.decrypt_fernet_key(encrypted, 'wrong', salt_b64)

    # ── Data encryption / decryption ─────────────────────────────────
    def test_encrypt_decrypt_data_roundtrip(self):
        key = self.em.generate_fernet_key()
        plaintext = 'SuperSecretPassword123!'
        cipher = self.em.encrypt_data(plaintext, key)
        assert cipher != plaintext  # encrypted is not plaintext
        assert self.em.decrypt_data(cipher, key) == plaintext

    def test_encrypted_data_is_base64(self):
        key = self.em.generate_fernet_key()
        cipher = self.em.encrypt_data('hello', key)
        # Fernet tokens are valid base64
        base64.urlsafe_b64decode(cipher)  # should not raise

    def test_different_encryptions_produce_different_ciphertext(self):
        """Fernet includes a timestamp/IV so identical plaintext
        yields different ciphertexts – important for security."""
        key = self.em.generate_fernet_key()
        c1 = self.em.encrypt_data('same', key)
        c2 = self.em.encrypt_data('same', key)
        assert c1 != c2

    def test_decrypt_with_wrong_key_fails(self):
        key1 = self.em.generate_fernet_key()
        key2 = self.em.generate_fernet_key()
        cipher = self.em.encrypt_data('secret', key1)
        import pytest
        with pytest.raises(Exception):
            self.em.decrypt_data(cipher, key2)

    def test_unicode_data_roundtrip(self):
        """Non-ASCII data should survive encryption round-trip."""
        key = self.em.generate_fernet_key()
        text = '密码管理器 — パスワード — Пароль'
        assert self.em.decrypt_data(self.em.encrypt_data(text, key), key) == text
