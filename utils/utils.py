import asyncio
import re
from decimal import Decimal
from urllib.parse import quote_plus
from playwright.async_api import async_playwright
from configs.site_configs import (kinguin)
from difflib import SequenceMatcher

def clean_price(price):
    price = re.sub(r"[^\d.]", "", price)
    if not price:
        raise ValueError("Invalid price")
    return Decimal(price)

def availablility_checker(game_title, title, site_found):
    # matches the game title against the sites cutting unnecessary details from the end.
    pattern = re.compile(
        rf"^{re.escape(game_title)}",
        re.IGNORECASE
    )
    match = pattern.search(title)
    if not match:
        print(f"{game_title} is unavailable on {site_found}")
        return False
    else:
        return True

def get_game_title(gamecount):
    if gamecount > 0:
        response = input("Would you like to continue adding games? y/n: ").lower()
        while response not in ("y", "n"):
            print("Thats not a y or n Try again.")
            response = input("Would you like to continue adding games? y/n: ").lower()
        if response == "n":
            return False
    return input("enter game title")