from decimal import Decimal
from utils.utils import clean_price, availablility_checker, get_game_title
from unittest.mock import patch
import pytest

#test price cleaner
def test_clean_price():
    assert clean_price("$19.99") == Decimal("19.99")

def test_clean_price_with_comma():
    assert clean_price("$1,299.99") == Decimal("1299.99")

def test_clean_price_with_currency():
    assert clean_price("19.99 USD") == Decimal("19.99")

def test_clean_price_invalid():
    with pytest.raises(ValueError):
        clean_price("Free")

# availablility_checker function
def test_availability_checker_match():
    result = availablility_checker("red dead redemption 2", "GTA VI", "don't matter")
    assert result is False

def test_availability_checker_no_match():
    result = availablility_checker("red dead redemption 2", "red dead redemption 2 pc steam account nonsense", "don't matter")
    assert result is True

# get_game_title_tests
def test_get_game_title_valid_input_first_loop():
    with patch("builtins.input", return_value="Joe Danger"):
        result = get_game_title(0)
    assert result == "Joe Danger"

def test_get_game_title_too_many_input():
    with patch("builtins.input", side_effect=["maybe", "y", ""]):
        result = get_game_title(1)
    assert result == ""

def test_get_game_title_indecisive():
    with patch("builtins.input", side_effect=["idk", "maybe", "I'm still not sure", "stop pressuring me", "y", "Katana Zero"]):
        result = get_game_title(5)
    assert result == "Katana Zero"

def test_get_game_title_done():
    with patch("builtins.input", return_value="n"):
        result = get_game_title(2)
    assert result is False
