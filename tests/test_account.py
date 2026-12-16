from dailyetude.domain.account import (
    normalize_username,
    validate_password,
    validate_username,
)


def test_normalize_username_strips_and_lowers():
    assert normalize_username("  Alice_01 ") == "alice_01"


def test_normalize_username_makes_full_width_half_width():
    assert normalize_username(" ＡＬＩＣＥ＿０１ ") == "alice_01"

def test_valid_username_has_no_error():
    assert validate_username("alice_01") is None


def test_username_with_2_chars_is_error():
    assert validate_username("ab") is not None


def test_username_with_3_and_20_chars_is_ok():
    assert validate_username("abc") is None
    assert validate_username("a" * 20) is None


def test_username_with_21_chars_is_error():
    assert validate_username("a" * 21) is not None


def test_username_with_japanese_is_error():
    assert validate_username("たろう") is not None


def test_username_with_full_width_letters_is_error():
    assert validate_username("ａｂｃ") is not None


def test_username_with_hyphen_is_error():
    assert validate_username("abc-def") is not None


def test_password_with_8_chars_is_ok():
    assert validate_password("a" * 8) is None


def test_password_with_7_chars_is_error():
    assert validate_password("a" * 7) is not None


def test_password_over_128_chars_is_error():
    assert validate_password("a" * 129) is not None