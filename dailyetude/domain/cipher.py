from cryptography.fernet import Fernet


class TextCipher:
    def __init__(self, key):
        self._fernet = Fernet(key)

    def encrypt(self, text):
        return self._fernet.encrypt(text.encode("utf-8")).decode("ascii")

    def decrypt(self, token):
        return self._fernet.decrypt(token.encode("ascii")).decode("utf-8")