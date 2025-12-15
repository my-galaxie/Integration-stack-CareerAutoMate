from cryptography.fernet import Fernet
from ..config import get_fernet


def encrypt_token(token: str) -> str:
    """Encrypt a token for secure storage."""
    fernet = get_fernet()
    return fernet.encrypt(token.encode()).decode()


def decrypt_token(encrypted_token: str) -> str:
    """Decrypt an encrypted token."""
    fernet = get_fernet()
    return fernet.decrypt(encrypted_token.encode()).decode()
