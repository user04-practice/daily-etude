import pytest
from cryptography.fernet import Fernet, InvalidToken

from dailyetude.domain.cipher import TextCipher

KEY = Fernet.generate_key()


def test_round_trip_keeps_japanese_text():
    cipher = TextCipher(KEY)
    assert cipher.decrypt(cipher.encrypt("夜の雨。\n「あ」")) == "夜の雨。\n「あ」"


def test_encrypted_text_does_not_contain_plain_text():
    token = TextCipher(KEY).encrypt("ひみつの文章")
    assert "ひみつ" not in token


def test_same_text_gives_different_tokens():
    cipher = TextCipher(KEY)
    assert cipher.encrypt("あ") != cipher.encrypt("あ")


def test_other_key_cannot_decrypt():
    token = TextCipher(KEY).encrypt("あ")
    with pytest.raises(InvalidToken):
        TextCipher(Fernet.generate_key()).decrypt(token)


def test_empty_text_round_trip():
    cipher = TextCipher(KEY)
    assert cipher.decrypt(cipher.encrypt("")) == ""