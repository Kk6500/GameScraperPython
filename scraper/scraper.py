import asyncio
from playwright.async_api import TimeoutError as PlaywrightTimeoutError
from configs.site_configs import (loaded, kinguin)
from utils.utils import (clean_price, availability_checker,site_results)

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

async def scrape_single_site(
    browser, site, game_title: str, url_title: str,
    game_dict: dict, state_lock: asyncio.Lock, semaphore: asyncio.Semaphore,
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

            title = None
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