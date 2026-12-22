import asyncio
from decimal import Decimal
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch
import scraper.scraper as scraper_mod


def _make_site():
    return SimpleNamespace(
        site_name="ExampleStore",
        target_url="https://store.example.com/game/",
        wait_selector=".catalog",
        game_card_selector=".game-card",
        title_selector=".game-title",
        price_selector=".game-price",
    )


def _make_playwright_mocks():
    title_locator = MagicMock()
    title_locator.first.inner_text = AsyncMock(return_value="Neon White")

    price_locator = MagicMock()
    price_locator.first.inner_text = AsyncMock(return_value="$19.99")

    gamecard = MagicMock()
    gamecard.wait_for = AsyncMock(return_value=None)

    def card_child_locator(selector: str):
        if selector == ".game-title":
            return title_locator
        if selector == ".game-price":
            return price_locator
        return MagicMock()

    gamecard.locator.side_effect = card_child_locator

    page = MagicMock()
    page.goto = AsyncMock(return_value=None)
    page.wait_for_selector = AsyncMock(return_value=None)
    page.locator.return_value.first = gamecard

    context = MagicMock()
    context.new_page = AsyncMock(return_value=page)
    context.close = AsyncMock(return_value=None)

    browser = MagicMock()
    browser.new_context = AsyncMock(return_value=context)

    return {
        "browser": browser,
        "context": context,
        "page": page,
        "gamecard": gamecard,
        "title_locator": title_locator,
        "price_locator": price_locator,
    }

def test_scrape_single_site_records_price_when_available(capsys):
    mocks = _make_playwright_mocks()
    site = _make_site()
    game_dict: dict = {}
    lock = asyncio.Lock()
    sem = asyncio.Semaphore(1)

    with (
        patch.object(scraper_mod, "cookie_rejecter", new=AsyncMock(return_value=None)) as mock_cookie,
        patch.object(scraper_mod, "clean_price", return_value=Decimal("19.99")) as mock_clean,
        patch.object(scraper_mod, "availability_checker", return_value=True) as mock_avail,
        patch.object(scraper_mod,"site_results", side_effect=lambda title, d, price, name: d.update({name: price}),
        ) as mock_results,
    ):
        asyncio.run(
            scraper_mod.scrape_single_site(
                browser=mocks["browser"],
                site=site,
                game_title="Neon White",
                url_title="neon-white",
                game_dict=game_dict,
                state_lock=lock,
                semaphore=sem,
            )
        )

    captured = capsys.readouterr()
    assert "ExampleStore loaded!" in captured.out
    assert game_dict == {"ExampleStore": Decimal("19.99")}
    mocks["page"].goto.assert_awaited_once_with("https://store.example.com/game/neon-white")
    mock_cookie.assert_awaited_once_with(site, mocks["page"])
    mock_clean.assert_called_once_with("$19.99")
    mock_avail.assert_called_once_with("Neon White", "Neon White", "ExampleStore")
    mock_results.assert_called_once_with("Neon White", game_dict, Decimal("19.99"), "ExampleStore")
    mocks["context"].close.assert_awaited_once()


def test_scrape_single_site_skips_when_unavailable():
    mocks = _make_playwright_mocks()
    site = _make_site()
    game_dict: dict = {}

    with (
        patch.object(scraper_mod, "cookie_rejecter", new=AsyncMock(return_value=None)),
        patch.object(scraper_mod, "clean_price", return_value=Decimal("19.99")),
        patch.object(scraper_mod, "availability_checker", return_value=False),
        patch.object(scraper_mod, "site_results") as mock_results,
    ):
        asyncio.run(
            scraper_mod.scrape_single_site(
                browser=mocks["browser"],
                site=site,
                game_title="Neon White",
                url_title="neon-white",
                game_dict=game_dict,
                state_lock=asyncio.Lock(),
                semaphore=asyncio.Semaphore(1),
            )
        )

    assert game_dict == {}
    mock_results.assert_not_called()
    mocks["context"].close.assert_awaited_once()


def test_scrape_single_site_gamecard_timeout_closes_context(capsys):
    mocks = _make_playwright_mocks()
    site = _make_site()
    game_dict: dict = {}

    timeout_cls = scraper_mod.PlaywrightTimeoutError
    mocks["gamecard"].wait_for = AsyncMock(side_effect=timeout_cls("timeout"))

    with (
        patch.object(scraper_mod, "cookie_rejecter", new=AsyncMock(return_value=None)),
        patch.object(scraper_mod, "site_results") as mock_results,
    ):
        asyncio.run(
            scraper_mod.scrape_single_site(
                browser=mocks["browser"],
                site=site,
                game_title="Neon White",
                url_title="neon-white",
                game_dict=game_dict,
                state_lock=asyncio.Lock(),
                semaphore=asyncio.Semaphore(1),
            )
        )

    captured = capsys.readouterr()
    assert "timed out trying to find the game listing" in captured.out
    assert game_dict == {}
    mock_results.assert_not_called()
    mocks["context"].close.assert_awaited_once()
