import asyncio
from urllib.parse import quote_plus
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeoutError
from configs.site_configs import (loaded, kinguin)
from utils.utils import (clean_price, availability_checker, get_game_title, cookie_rejecter, 
site_results, add_api_results, determine_cheapest, write_to_file, cheapest_website)
from api.api import search_game, get_game_prices
from dotenv import load_dotenv

load_dotenv()

MAX_CONCURRENT_SITES = 2
async def scrape_single_site(
    browser,
    site,
    game_title: str,
    url_title: str,
    game_dict: dict,
    state_lock: asyncio.Lock,
    semaphore: asyncio.Semaphore,
):
    async with semaphore:
        context = await browser.new_context(
            viewport={"width": 1920, "height": 1080},
            locale="en-US",
        )
        page = await context.new_page()
        try:
            await page.goto(site.target_url + url_title)
            await page.wait_for_selector(site.wait_selector, state="visible")
            print(f"{site.site_name} loaded!")

            await cookie_rejecter(site, page)

            gamecard = page.locator(site.game_card_selector).first
            try: 
                await gamecard.wait_for(state ="visible",timeout = 4000)
            except PlaywrightTimeoutError:
                print(f"timed out trying to find the game listing on {site}")
                return

            try:
                title = await gamecard.locator(site.title_selector).first.inner_text(timeout=4000)
                print(title)
            except PlaywrightTimeoutError:
                print(f"timed out trying to find the {game_title} listing on {site}")

            dirty_price = None
            try:
                dirty_price = await gamecard.locator(site.price_selector).first.inner_text(timeout=4000)
                print(dirty_price)
            except PlaywrightTimeoutError:
                print(f"timed out trying to find the {game_title} price listing on {site}")
            price = None
            price = clean_price(dirty_price)
            site_found = site.site_name

            if not availability_checker(game_title, title, site_found):
                return

            async with state_lock:
                site_results(game_title, game_dict, price, site_found)

        except Exception as e:
            print(f"[{site.site_name}] Error for '{game_title}': {e}")
        finally:
            await context.close()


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