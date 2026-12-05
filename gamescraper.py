import asyncio
import re
import os
import httpx
from decimal import Decimal
from urllib.parse import quote_plus
from playwright.async_api import async_playwright
from configs.site_configs import (loaded, kinguin)
from difflib import SequenceMatcher
from utils.utils import clean_price, availablility_checker, get_game_title, cookie_rejecter, site_results, add_api_results
from api.api import search_game, get_game_prices
from dotenv import load_dotenv

load_dotenv()


    
async def scrape_sites():
    async with async_playwright() as playwright:

        browser = await playwright.firefox.launch(
            headless=False,
                firefox_user_prefs={
                "dom.webdriver.enabled": False,
                "useAutomationExtension": False
                }
        )
        gamecount = 0
        configs = [loaded, kinguin]
        while gamecount < 10:
            game_title = get_game_title(gamecount)
            if game_title is False:
                break

            url_title = quote_plus(game_title)

            game_dict = {}

            for site in configs:
                #browser specs
                context = await browser.new_context(
                    viewport={"width": 1920, "height": 1080},
                    locale="en-US"
                )
                #creates new page goes site and waits for it to load
                page = await context.new_page()
                try:
                    await page.goto(site.target_url + url_title)
                    await page.wait_for_selector(
                        site.wait_selector,
                        state="visible"
                    )
                    print(f"{site.site_name} loaded!")

                    #await page.pause()

                    #rejects cookies if needed
                    await cookie_rejecter(site, page)

                    #grabs gamecard
                    gamecard = page.locator(site.game_card_selector).first
                    #grabs title
                    title = await gamecard.locator(site.title_selector).first.inner_text()
                    print(title)
                    #grabs price
                    game_price = await gamecard.locator(site.price_selector).first.inner_text()
                    print(game_price)


                    game_price = clean_price(game_price)

                    site_found = (site.site_name)


                    #matches the game title against the sites cutting unnecessary details from the end.
                    if not availablility_checker(game_title, title, site_found):
                        continue

                    # if first time game is added regardless if already in the list it will only update if the new site/storefront is cheaper.
                    site_results(game_title, game_dict, game_price, site_found)

                    game_id = await search_game(game_title)
                    itad_prices = await get_game_prices(game_id)

                    print(itad_prices)
                    #{'current_price': 50.99, 'current_shop': 'PlanetPlay', 'historical_low': 29.95, 'historical_low_shop': 'GameBillet'}
                    itad_current_price = itad_prices['current_price']
                    itad_current_price_shop = itad_prices['current_shop']
                    itad_historical_low = itad_prices['historical_low']
                    itad_historical_low_shop = itad_prices['historical_low_shop']
                    
                    

                except Exception as e:
                    print(f"Error: {e}")

                finally:
                    await context.close()
                    
            #adds api results to game dict
            add_api_results(game_dict, game_title, itad_prices)
            print(game_dict)
            gamecount += 1



        await browser.close()


if __name__ == "__main__":
    asyncio.run(scrape_sites())

# something for parallelization per site. 
# finally implement something for github actions
#hings like the Page Object Model (POM), fixtures, parallel test execution, reporting (like Allure), and handling flaky tests.
# • Expand your testing scope: Look into contract testing, mocking/stubbing APIs, and containerized test runs with Docker.