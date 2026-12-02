import asyncio
import re
from decimal import Decimal
from urllib.parse import quote_plus
from playwright.async_api import async_playwright
from configs.site_configs import (loaded, kinguin)
from difflib import SequenceMatcher
from utils.utils import clean_price, availablility_checker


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
        configs = [kinguin]
        while gamecount < 10:
            if gamecount > 0:
                response = input(
                    "Would you like to continue adding games? y/n: "
                ).lower()
                if response == "n":
                    break
                elif response != "y":
                    print("Thats not a y or n Try again.")
                    continue

            print("Enter the game name:")
            game_title = input()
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
                    title_element = gamecard.locator(site.title_selector).first
                    title = await title_element.get_attribute("title")
                    #grabs price
                    price_element = gamecard.locator(site.price_selector).first
                    game_price = await price_element.inner_text()
                    game_price = clean_price(game_price)
                    site_found = (site.site_name)


                    #matches the game title against the sites cutting unnecessary details from the end.
                    availablility_checker(game_title, title, site_found)

                    # if first time game is added regardless if already in the list it will only update if the new site/storefront is cheaper.
                    if title not in game_dict:
                        game_dict[game_title] = [game_price, site_found]
                    elif Decimal(game_price) < Decimal(game_dict[title][0]):
                        game_dict[game_title] = [game_price, site_found]
                    print(game_dict)


                except Exception as e:
                    print(f"Error: {e}")

                finally:
                    await context.close()

            gamecount += 1

        await browser.close()


if __name__ == "__main__":
    asyncio.run(scrape_sites())

# implement more sites
# something for parallelization per site. 
# something for api call and comparing maybe bring sql in if possible
# finally implement something for github actions