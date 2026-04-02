"""
Key Manager — Generates and retrieves the AES-256 (Fernet) master key securely.
"""
import os
import logging
from cryptography.fernet import Fernet
from dotenv import load_dotenv

logger = logging.getLogger(__name__)

# Try to load existing .env variables
load_dotenv()

# We will look for ENCRYPTION_KEY in .env, or a local secret file as fallback
SECRET_KEY_FILE = os.path.join(os.path.dirname(__file__), "..", "..", "..", ".encryption.key")
SECRET_KEY_FILE = os.path.abspath(SECRET_KEY_FILE)


def _generate_and_save_new_key() -> bytes:
    """Generates a new Fernet key and saves it to a hidden file."""
    key = Fernet.generate_key()
    
    with open(SECRET_KEY_FILE, "wb") as f:
        f.write(key)
        
    logger.warning("🛡️  [SECURITY] No ENCRYPTION_KEY found. Generated a new master key!")
    logger.warning(f"🛡️  [SECURITY] Saved to: {SECRET_KEY_FILE}")
    logger.warning("🛡️  [SECURITY] IMPORTANT: Please copy this key into your .env file as ENCRYPTION_KEY=... and NEVER lose it!")
    
    return key


def get_cipher() -> Fernet:
    """Returns a Fernet cipher instance loaded with the master key."""
    # 1. Check Environment Variables first
    key_str = os.environ.get("ENCRYPTION_KEY")
    if key_str:
        return Fernet(key_str.encode("utf-8"))

    # 2. Check hidden key file fallback
    if os.path.exists(SECRET_KEY_FILE):
        with open(SECRET_KEY_FILE, "rb") as f:
            key = f.read().strip()
            if key:
                return Fernet(key)

    # 3. Generate a new key if none exist
    key = _generate_and_save_new_key()
    return Fernet(key)
