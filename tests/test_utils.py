from decimal import Decimal
from utils.utils import (clean_price, availability_checker, get_game_title, 
                         add_api_results, determine_cheapest, cheapest_website)
# from unittest.mock import patch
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
def test_availability_checker_no_match():
    result = availability_checker("red dead redemption 2", "GTA VI", "don't matter")
    assert result is False

def test_availability_checker_match():
    result = availability_checker("red dead redemption 2", "red dead redemption 2 pc steam account nonsense", "don't matter")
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

#add_api_results
def test_add_api_results_populates_entries():
    itad_dict = {}
    itad_prices = {
        "historical_low": Decimal("2.49"),
        "historical_low_shop": "Humble",
        "current_price": Decimal("6.99"),
        "current_shop": "Steam",
    }
    add_api_results(itad_dict, "neon white", itad_prices)

    assert itad_dict["neon white"] == [
        ["API historical low", Decimal("2.49"), "Humble"],
        ["API current low", Decimal("6.99"), "Steam"],
    ]

def test_add_api_results_none():
    itad_dict = {}
    itad_prices = {
        "historical_low": None,
        "historical_low_shop": None,
        "current_price": None,
        "current_shop": None,
    }
    add_api_results(itad_dict, "elden ring", itad_prices)

    assert itad_dict["elden ring"] == [
        ["API historical low",None,None],
        ["API current low",None,None],
    ]

def test_add_api_results_missing_keys_raises():
    itad_dict = {}
    partial_prices = {"historical_low": None}

    with pytest.raises(KeyError):
        add_api_results(itad_dict, "elden ring", partial_prices)


#determine cheapest
def test_website_beats_historical_low():
    offers = []
    determine_cheapest(
        website_lowest=Decimal("1.98"),
        itad_historical_low=Decimal("2.49"),
        game_title="megabonk",
        website_lowest_store="Kinguin",
        cheapest_offers=offers,
        itad_current_price=Decimal("6.99"),
        itad_current_price_shop="Steam",
    )
    assert offers == [["megabonk", Decimal("1.98"), "Kinguin"]]

def test_website_beats_current_but_not_historical():
    offers = []
    determine_cheapest(
        website_lowest=Decimal("4.50"),
        itad_historical_low=Decimal("2.49"),
        game_title="neon white",
        website_lowest_store="Loaded",
        cheapest_offers=offers,
        itad_current_price=Decimal("6.99"),
        itad_current_price_shop="Steam",
    )
    assert offers == [["neon white", Decimal("4.50"), "Loaded"]]

def test_tie_falls_into_else_branch():
    offers = []
    determine_cheapest(
        website_lowest=Decimal("6.99"),
        itad_historical_low=Decimal("2.49"),
        game_title="neon white",
        website_lowest_store="Kinguin",
        cheapest_offers=offers,
        itad_current_price=Decimal("6.99"),
        itad_current_price_shop="Steam",
    )
    assert offers == [["neon white", Decimal("6.99"), "Steam"]]

def test_cheapest_website_normal():
    game_dict = {
        "hollowknight": [[Decimal(5.00), "kinguin"],[Decimal(6.00), "steam"],]}
    game_title = "hollowknight"
    cheapest_website_results = cheapest_website(game_dict,game_title)

    assert cheapest_website_results == (Decimal(5.00), "kinguin")


def test_cheapest_website_tie():
    game_dict = {
        "hollowknight": [[Decimal(5.00), "kinguin"],[Decimal(5.00), "steam"],]}
    game_title = "hollowknight"
    cheapest_website_results = cheapest_website(game_dict,game_title)

    assert cheapest_website_results == (Decimal(5.00), "steam")

def test_cheapest_website_solo():
    game_dict = {
        "hollowknight": [[Decimal(5.00), "steam"],]}
    game_title = "hollowknight"
    cheapest_website_results = cheapest_website(game_dict,game_title)

    assert cheapest_website_results == (Decimal(5.00), "steam")
