import bcrypt
import re

EMAIL_PATTERN = re.compile(r"^[^\s@]+@[^\s@]+\.[^\s@]+$")


def is_valid_email(email: str) -> bool:
    return isinstance(email, str) and bool(EMAIL_PATTERN.fullmatch(email.strip()))

def hash_password(password: str) -> str:
    """
    Hash a plaintext password using bcrypt
    """
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def check_password(password: str, hashed: str) -> bool:
    """
    Verify a plaintext password against a bcrypt hash
    """
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))
    except Exception:
        return False

def sanitize_input(text: str) -> str:
    """
    Basic input sanitization to strip html tags and prevent simple XSS
    """
    if not isinstance(text, str):
        return text
    # Strip HTML tags
    clean = re.sub(r'<[^>]*>', '', text)
    return clean.strip()
