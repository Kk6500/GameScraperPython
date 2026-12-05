import asyncio
import re
from decimal import Decimal
from urllib.parse import quote_plus
from playwright.async_api import async_playwright
from configs.site_configs import (kinguin)
from difflib import SequenceMatcher

#removes anything that isn't a number or .
def clean_price(price):
    price = re.sub(r"[^\d.]", "", price)
    if not price:
        raise ValueError("Invalid price")
    return Decimal(price)

#matches the game title against the sites found title to determine if available
def availablility_checker(game_title, title, site_found):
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

#lets the user determine if they want to continue looking for more games breaks and if so what game
def get_game_title(gamecount):
    if gamecount > 0: 
        response = input("Would you like to continue adding games? y/n: ").lower()
        while response not in ("y", "n"):
            print("Thats not a y or n Try again.")
            response = input("Would you like to continue adding games? y/n: ").lower()
        if response == "n":
            return False
    return input("enter game title: ")

# rejects the cookie notification if needed
async def cookie_rejecter(site, page):
    if site.cookie_reject != "":
        try:
            await page.locator(site.cookie_reject).wait_for(
                state="visible",
                timeout=2500
            )
            await page.locator(site.cookie_reject).click()
        except:
            pass

# adds price and the site it was found into gamedict bound to key title
def site_results(game_title, game_dict, game_price, site_found):
    if game_title not in game_dict:
        game_dict[game_title] = []
    game_dict[game_title].append([game_price, site_found])
    print(game_dict)

# adds price and the site it was found into gamedict bound to key title
def add_api_results(itad_dict, game_title, itad_prices):
    itad_dict[game_title] = []
    itad_dict[game_title].append(["API historical low", itad_prices['historical_low'],itad_prices["historical_low_shop"]])
    itad_dict[game_title].append(["API current low", itad_prices['current_price'], itad_prices['current_shop']])
