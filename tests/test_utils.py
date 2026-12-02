from decimal import Decimal
from utils.utils import clean_price, availablility_checker
import pytest

def test_clean_price():
    assert clean_price("$19.99") == Decimal("19.99")

def test_clean_price_with_comma():
    assert clean_price("$1,299.99") == Decimal("1299.99")

def test_clean_price_with_currency():
    assert clean_price("19.99 USD") == Decimal("19.99")

def test_clean_price_invalid():
    with pytest.raises(ValueError):
        clean_price("Free")

# availablility_checker(game_title, title, site_found):
def test_availability_checker_match():
    result = availablility_checker("red dead redemption 2", "GTA VI", "don't matter")
    assert result is False

def test_availability_checker_no_match():
    result = availablility_checker("red dead redemption 2", "red dead redemption 2 pc steam account nonsense", "don't matter")
    assert result is True
