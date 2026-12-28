[![Tests](https://github.com/Kk6500/GameScraperPython/actions/workflows/tests.yml/badge.svg?branch=main)][![Tests](https://github.com/Kk6500/GameScraperPython/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/Kk6500/GameScraperPython/actions/workflows/tests.yml)

# Game Price Scraper & QA Validation Suite

Async Python price-comparison and QA validation tool that scrapes PC game storefront listings with Playwright, normalizes prices with `Decimal`, and compares results against IsThereAnyDeal current and historical lows (written to `results.txt`).

## Features

- **Config-Driven Playwright Scraping:** Uses `SiteScraperConfig` dataclasses (`configs/site_configs.py`) to isolate **site URLs**, **wait selectors**, **card/title/price locators**, and **cookie-banner dismissal rules** per storefront.
- **Exact Price Normalization:** Parses currency strings into `Decimal` values to avoid floating-point rounding errors during price comparisons.
- **API Baseline Comparison:** Queries IsThereAnyDeal (`api/api.py`) for **game IDs**, **current lowest prices**, and **historical lows**, then compares them against scraped storefront prices.
- **Testing & CI:** Uses `pytest` with shared fixtures (`conftest.py`), factory helpers (`helpers.py`), API unit tests (`test_api.py`), utility tests (`test_utils.py`), containerized test runs (`Dockerfile.test`), and GitHub Actions CI on pushes and pull requests.

## Project Structure

```text
.
├── .github/
│   └── workflows/
│       └── tests.yml       # Automated pytest CI workflow
├── api/
│   └── api.py              # IsThereAnyDeal API lookup and price helpers
├── configs/
│   └── site_configs.py     # Storefront scraper configurations
├── scraper/                # Playwright storefront scrapers
├── tests/
│   ├── conftest.py         # Shared pytest fixtures
│   ├── helpers.py          # Pure test factory/helper functions
│   ├── test_api.py         # API client unit tests
│   └── test_utils.py       # Unit tests for utility helpers
├── utils/
│   └── utils.py            # Price cleaning, title matching, and result helpers
├── .env.example            # Example environment variables
├── Dockerfile.test         # Containerized test environment
├── main.py                 # Async scraping and comparison entry point
└── README.md
```

## Setup & Usage

1. Install dependencies and Playwright browsers:
   ```bash
   pip install -r requirements.txt
   playwright install chromium
   ```

2. Configure environment variables (edit `.env` with your API key):
   ```bash
   cp .env.example .env
   ```

3. Run the scraper:
   ```bash
   python main.py
   ```

4. Run unit tests:
   ```bash
   pytest
   ```

5. Run tests in Docker:
   ```bash
   docker build -f Dockerfile.test -t gamescraper-tests .
   docker run --rm gamescraper-tests
   ```
