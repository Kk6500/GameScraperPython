import asyncio
import re
from decimal import Decimal
from urllib.parse import quote_plus
from playwright.async_api import async_playwright
from configs.site_configs import (loaded, kinguin)
from difflib import SequenceMatcher
from utils.utils import clean_price, availablility_checker, get_game_title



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

                    await page.pause()

                    #rejects cookies if needed
                    if site.cookie_reject != "":
                        try:
                            await page.locator(site.cookie_reject).wait_for(
                                state="visible",
                                timeout=2500
                            )
                            await page.locator(site.cookie_reject).click()
                        except:
                            pass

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
                    if game_title not in game_dict:
                        game_dict[game_title] = []
                    game_dict[game_title].append([game_price, site_found])
                    print(game_dict)


                except Exception as e:
                    print(f"Error: {e}")

                finally:
                    await context.close()

            gamecount += 1

        await browser.close()


if __name__ == "__main__":
    asyncio.run(scrape_sites())

# something for parallelization per site. 
# something for api call and comparing maybe bring sql in if possible
# finally implement something for github actions
#hings like the Page Object Model (POM), fixtures, parallel test execution, reporting (like Allure), and handling flaky tests.
# • Expand your testing scope: Look into contract testing, mocking/stubbing APIs, and containerized test runs with Docker.