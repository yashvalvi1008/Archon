"""
Encryption Module — Handles AES-256 encryption.
"""
import logging
from app.core.security.key_manager import get_cipher

logger = logging.getLogger(__name__)


def encrypt_file(source_path: str, dest_path: str) -> str:
    """
    Encrypts the file at source_path using the master key.
    Writes the ciphertext to dest_path.
    Returns dest_path.
    """
    if not dest_path.endswith(".enc"):
        dest_path += ".enc"

    try:
        cipher = get_cipher()
        
        # Read plaintext
        with open(source_path, "rb") as f:
            plaintext = f.read()
            
        # Encrypt (Fernet requires the entire file in memory)
        # For huge gigabyte files, we'd use a streaming cipher (like AES-GCM directly).
        # But Fernet is perfect for standard file backups.
        ciphertext = cipher.encrypt(plaintext)
        
        # Write ciphertext
        with open(dest_path, "wb") as f:
            f.write(ciphertext)
            
        return dest_path
        
    except Exception as e:
        logger.error(f"[ENCRYPTION FAIL] Could not encrypt {source_path}: {e}")
        raise


def decrypt_file(source_path: str, dest_path: str) -> str:
    """
    Decrypts the file at source_path using the master key.
    Writes the plaintext to dest_path.
    Returns dest_path.
    """
    try:
        cipher = get_cipher()
        
        # Read ciphertext
        with open(source_path, "rb") as f:
            ciphertext = f.read()
            
        # Decrypt
        plaintext = cipher.decrypt(ciphertext)
        
        # Write plaintext
        with open(dest_path, "wb") as f:
            f.write(plaintext)
            
        return dest_path
        
    except Exception as e:
        logger.error(f"[DECRYPTION FAIL] Could not decrypt {source_path}. Wrong key or tampered file!: {e}")
        raise
