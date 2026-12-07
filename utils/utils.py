import re
from decimal import Decimal
from playwright.async_api import TimeoutError
from pathlib import Path

#removes anything that isn't a number or .
def clean_price(price: str) -> Decimal:
    price = re.sub(r"[^\d.]", "", price)
    if not price:
        raise ValueError("Invalid price")
    return Decimal(price)

#matches the game title against the sites found title to determine if available
def availability_checker(game_title, title, site_found):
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
        except TimeoutError:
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

def determine_cheapest(website_lowest, itad_historical_low, game_title, website_lowest_store, cheapest_offers, itad_current_price, itad_current_price_shop):
    if website_lowest < itad_historical_low:
        price_result = f"{game_title} for {website_lowest} on {website_lowest_store} is lower than {itad_historical_low} we beat the all time price api"
        cheapest_offers.append([game_title, website_lowest, website_lowest_store])
    elif website_lowest < itad_current_price:
        price_result = f"{game_title} for{website_lowest} on {website_lowest_store} is lower than {itad_current_price} we beat the current price api"
        cheapest_offers.append([game_title, website_lowest, website_lowest_store])
    else:
        price_result = f"{game_title} for {itad_current_price} on {itad_current_price_shop} is lower than {website_lowest} on {website_lowest_store} the api did its job"
        cheapest_offers.append([game_title, itad_current_price, itad_current_price_shop])
    print(price_result)
    print(cheapest_offers)

def write_to_file(cheapest_offers):
    #resets old results
    output_file = Path("results.txt")
    output_file.write_text("", encoding="utf-8")  
    #writes new results
    with open("results.txt", "w", encoding="utf-8") as f:
        f.write("The cheapest options for each game were: \n")
        for game, price, store in cheapest_offers:
            f.write(f"['{game}', '${price}', '{store}']\n")

def cheapest_website(game_dict, game_title):
    website_lowest = 9999
    website_lowest_store = ""
    prices = game_dict[game_title]
    for game_price123 in prices:
        if game_price123[0] < website_lowest:
            website_lowest = game_price123[0]
            website_lowest_store = game_price123[1]
    return website_lowest, website_lowest_store