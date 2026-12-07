import asyncio
from urllib.parse import quote_plus
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from configs.site_configs import (loaded, kinguin)
from utils.utils import (clean_price, availability_checker, get_game_title, cookie_rejecter, 
site_results, add_api_results, determine_cheapest, write_to_file, cheapest_website)
from api.api import search_game, get_game_prices
from dotenv import load_dotenv
from scraper.scraper import scrape_single_site

load_dotenv()

MAX_CONCURRENT_SITES = 2

async def scrape_sites():
    async with async_playwright() as playwright:
        browser = await playwright.firefox.launch(
            headless=False,
                firefox_user_prefs={
                "dom.webdriver.enabled": False,
                "useAutomationExtension": False
                }
        )
        configs = [loaded, kinguin]
        game_dict = {}
        cheapest_offers = []
        state_lock = asyncio.Lock()
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_SITES)
        try:
            gamecount = 0
            while gamecount < 10:
                game_title = get_game_title(gamecount)
                if game_title is False:
                    break

                url_title = quote_plus(game_title)

                # Run all configured sites for this game_title concurrently
                await asyncio.gather(*(scrape_single_site
                                       (browser=browser,site=site,game_title=game_title,url_title=url_title,
                                        game_dict=game_dict,state_lock=state_lock,semaphore=semaphore,)
                        for site in configs))

                itad_prices = None
                game_id = await search_game(game_title)
                if game_id is not None:
                    itad_prices = await get_game_prices(game_id)
                        
                #adds api results to game dict
                itad_dict = {}
                add_api_results(itad_dict, game_title, itad_prices)
                print(itad_dict)

                print(itad_prices)
                itad_current_price = itad_prices['current_price']
                itad_current_price_shop = itad_prices['current_shop']
                itad_historical_low = itad_prices['historical_low']
                #itad_historical_low_shop = itad_prices['historical_low_shop']

                #finds the lowest website price
                cheapest_website_results = cheapest_website(game_dict, game_title)
                website_lowest = cheapest_website_results[0]
                website_lowest_store = cheapest_website_results[1]
                determine_cheapest(website_lowest,itad_historical_low,game_title,website_lowest_store,
                                   cheapest_offers,itad_current_price,itad_current_price_shop,)

                write_to_file(cheapest_offers)
                gamecount += 1
        finally:
            await browser.close()

if __name__ == "__main__":
    asyncio.run(scrape_sites())
# finally implement something for github actions
# things like the Page Object Model (POM), fixtures, parallel test execution, reporting (like Allure), and handling flaky tests.
# • Expand your testing scope: Look into contract testing, mocking/stubbing APIs, and containerized test runs with Docker.