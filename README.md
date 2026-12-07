# **Game Price Scraper & QA Validation Suite**

A Python price-comparison tool that scrapes PC game storefront listings with **Playwright** and compares scraped prices against **current** and **historical lows** from the **IsThereAnyDeal API**. Results are written to `results.txt`.

## **Features**

- **Config-Driven Playwright Scraping:** Uses `SiteScraperConfig` dataclasses (`configs/site_configs.py`) to isolate **site URLs**, **wait selectors**, **card/title/price locators**, and **cookie-banner dismissal rules** per storefront.
- **Exact Price Normalization:** Parses currency strings into `Decimal` values to avoid floating-point rounding errors during price comparisons.
- **API Baseline Comparison:** Queries IsThereAnyDeal (`api/api.py`) for **game IDs**, **current lowest prices**, and **historical lows**, then compares them against scraped storefront prices.
- **Unit Testing:** Includes `pytest` test coverage for **price cleaning**, **title matching**, and **interactive prompt handling**.

## **Project Structure**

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


## Setup & Usage
```
1. Install dependencies and Playwright browsers:
   ```
   pip install -r requirements.txt
   playwright install chromium
   ```

2. Configure environment variables (edit .env with your API key):
    ```
    cp .env.example .env
    ```

3. Run the scraper:
    ```
    python main.py
    ```

4. Run unit tests:
    ```
    pytest
    ```
```