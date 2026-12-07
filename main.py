import asyncio
from urllib.parse import quote_plus
from decimal import Decimal
from playwright.async_api import async_playwright
from configs.site_configs import (loaded, kinguin)
from utils.utils import clean_price, availability_checker, get_game_title, cookie_rejecter, site_results, add_api_results
from api.api import search_game, get_game_prices
from dotenv import load_dotenv
from pathlib import Path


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
        game_dict = {}
        cheapest_offers = []
        while gamecount < 10:
            game_title = get_game_title(gamecount)
            if game_title is False:
                break

            url_title = quote_plus(game_title)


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
                    if not availability_checker(game_title, title, site_found):
                        continue

                    # if first time game is added regardless if already in the list it will only update if the new site/storefront is cheaper.
                    site_results(game_title, game_dict, game_price, site_found)

                    game_id = await search_game(game_title)
                    if game_id is not None:
                        itad_prices = await get_game_prices(game_id)

                    print(itad_prices)
                    itad_current_price = itad_prices['current_price']
                    itad_current_price_shop = itad_prices['current_shop']
                    itad_historical_low = itad_prices['historical_low']
                    itad_historical_low_shop = itad_prices['historical_low_shop']

                    #finds the lowest website price
                    website_lowest = 9999
                    website_lowest_store = ""
                    prices = game_dict[game_title]
                    for game_price123 in prices:
                        if game_price123[0] < website_lowest:
                            website_lowest = game_price123[0]
                            website_lowest_store = game_price123[1]

                except Exception as e:
                    print(f"Error: {e}")

                finally:
                    await context.close()
                    
            #adds api results to game dict
            itad_dict = {}
            add_api_results(itad_dict, game_title, itad_prices)
            print(itad_dict)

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


            gamecount += 1

        #resets old results
        output_file = Path("results.txt")
        output_file.write_text("", encoding="utf-8")  
        #writes new results
        with open("results.txt", "w", encoding="utf-8") as f:
            for list in cheapest_offers:
                f.write(f"{list}\n")

        await browser.close()


if __name__ == "__main__":
    asyncio.run(scrape_sites())


# something for parallelization per site. 
# finally implement something for github actions
# things like the Page Object Model (POM), fixtures, parallel test execution, reporting (like Allure), and handling flaky tests.
# • Expand your testing scope: Look into contract testing, mocking/stubbing APIs, and containerized test runs with Docker.