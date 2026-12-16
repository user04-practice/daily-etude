import re
import unicodedata

USERNAME_PATTERN = re.compile(r"[a-z0-9_]{3,20}")
PASSWORD_MIN_LENGTH = 8
PASSWORD_MAX_LENGTH = 128


def normalize_username(username):
    return unicodedata.normalize("NFKC", username).strip().lower()


def validate_username(username):
    if not USERNAME_PATTERN.fullmatch(username):
        return "ユーザー名は半角英数字と _ で、3〜20字にしてください"
    return None


def validate_password(password):
    if not PASSWORD_MIN_LENGTH <= len(password) <= PASSWORD_MAX_LENGTH:
        return f"パスワードは{PASSWORD_MIN_LENGTH}〜{PASSWORD_MAX_LENGTH}字にしてください"
    return None