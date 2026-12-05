# Game Price Scraper & QA Validation Suite

A Python price-comparison tool that scrapes PC game storefront listings with Playwright and compares scraped prices against current and historical lows from the IsThereAnyDeal API.

## Features

- **Config-driven Playwright scraping:** Uses `SiteScraperConfig` dataclasses (`configs/site_configs.py`) to isolate site URLs, wait selectors, card/title/price locators, and cookie-banner dismissal rules per storefront.
- **Price normalization:** Parses currency strings into `Decimal` values to avoid floating-point rounding errors during price comparisons.
- **API baseline comparison:** Queries IsThereAnyDeal (`api/api.py`) for game IDs, current lowest prices, and historical lows, then compares them against scraped storefront prices.
- **Unit testing:** Includes `pytest` test coverage for price cleaning, title matching, and interactive prompt handling.

## Project Structure

```text
.
├── api/
│   └── api.py              # IsThereAnyDeal API lookup and price helpers
├── configs/
│   └── site_configs.py     # Storefront scraper configurations
├── tests/
│   └── test_utils.py       # Unit tests for utility helpers
├── utils/
│   └── utils.py            # Price cleaning, title matching, and result helpers
├── .env.example            # Example environment variables
├── main.py                 # Async scraping and comparison entry point
└── README.md