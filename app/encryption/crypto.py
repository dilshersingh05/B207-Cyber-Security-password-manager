import os
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

class EncryptionManager:
    def generate_fernet_key(self) -> bytes:
        return Fernet.generate_key()
    
    def derive_key_from_password(self, password: str, salt: bytes = None) -> tuple:
        if salt is None:
            salt = os.urandom(16)
        
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key, salt
    
    def encrypt_fernet_key(self, fernet_key: bytes, password: str) -> tuple:
        derived_key, salt = self.derive_key_from_password(password)
        fernet = Fernet(derived_key)
        encrypted = fernet.encrypt(fernet_key)
        return encrypted.decode(), base64.b64encode(salt).decode()
    
    def decrypt_fernet_key(self, encrypted_key: str, password: str, salt_b64: str) -> bytes:
        salt = base64.b64decode(salt_b64)
        derived_key, _ = self.derive_key_from_password(password, salt)
        fernet = Fernet(derived_key)
        return fernet.decrypt(encrypted_key.encode())
    
    def encrypt_data(self, data: str, key: bytes) -> str:
        fernet = Fernet(key)
        return fernet.encrypt(data.encode()).decode()
    
    def decrypt_data(self, encrypted_data: str, key: bytes) -> str:
        fernet = Fernet(key)
        return fernet.decrypt(encrypted_data.encode()).decode()
