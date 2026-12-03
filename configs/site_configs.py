from dataclasses import dataclass

@dataclass
class SiteScraperConfig:
    site_name: str
    target_url: str
    wait_selector: str
    game_card_selector: str
    title_selector: str
    price_selector: str
    cookie_reject: str

loaded = SiteScraperConfig(
    site_name="Loaded",
    target_url="https://www.loaded.com/#q=",
    wait_selector="div.algolia-instant-selector-results",
    game_card_selector="div.flex-grow.flex.flex-col.result.algolia-item",
    title_selector = "xpath=.//p[@itemprop='name']/a",
    price_selector = "xpath=.//span[@itemprop='lowPrice']",
    cookie_reject=""
)

kinguin = SiteScraperConfig(
    site_name="Kinguin",
    target_url="https://www.kinguin.net/listing?active=1&hideUnavailable=0&type=all&phrase=",
    wait_selector="div.c-page__wrapper",
    game_card_selector="//*[@itemtype='https://schema.org/Product']",
    title_selector='h3[itemprop="name"]',
    price_selector="span.min",
    cookie_reject="get_by_role('button', name='Reject All')"
)

# greenmangaming = SiteScraperConfig(
#     site_name="GreenManGaming",
#     target_url="https://www.greenmangaming.com/search?query=",
#     wait_selector="div.container",
#     game_card_selector="...",
#     title_selector="...",
#     price_selector="...",
#     cookie_reject=""
# )