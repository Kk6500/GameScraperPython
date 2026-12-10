import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
import httpx
import pytest
from api.api import search_game


@pytest.fixture
def mock_async_client():
    mock_client = AsyncMock()
    mock_client_cls = MagicMock()
    mock_client_cls.return_value.__aenter__.return_value = mock_client
    mock_client_cls.return_value.__aexit__.return_value = None

    with patch("api.api.httpx.AsyncClient", mock_client_cls):
        yield mock_client


def _make_mock_response(json_data: dict, status_code: int = 200) -> MagicMock:
    response = MagicMock()
    response.status_code = status_code
    response.json.return_value = json_data
    request = httpx.Request("GET", "https://api.isthereanydeal.com/games/lookup/v1")
    if status_code >= 400:
        response.raise_for_status.side_effect = httpx.HTTPStatusError(
            f"HTTP {status_code}", request=request, response=response
        )
    else:
        response.raise_for_status.return_value = None
    return response


def test_search_game_found_returns_id(monkeypatch, mock_async_client):
    monkeypatch.setenv("ITAD_API_KEY", "test-key-123")
    mock_async_client.get.return_value = _make_mock_response(
        {"found": True, "game": {"id": "018d937f-test-id", "title": "Neon White"}}
    )

    game_id = asyncio.run(search_game("Neon White"))

    assert game_id == "018d937f-test-id"
    mock_async_client.get.assert_awaited_once_with(
        "https://api.isthereanydeal.com/games/lookup/v1",
        headers={"ITAD-API-Key": "test-key-123", "Accept": "application/json"},
        params={"title": "Neon White"},
    )


def test_search_game_not_found_returns_none(capsys, monkeypatch, mock_async_client):
    monkeypatch.setenv("ITAD_API_KEY", "test-key-123")
    mock_async_client.get.return_value = _make_mock_response({"found": False})

    game_id = asyncio.run(search_game("Nonexistent Game"))

    captured = capsys.readouterr()
    assert game_id is None
    assert "Nonexistent Game was not found on IsThereAnyDeal." in captured.out


def test_search_game_http_error_raises(monkeypatch, mock_async_client):
    monkeypatch.setenv("ITAD_API_KEY", "test-key-123")
    mock_async_client.get.return_value = _make_mock_response({}, status_code=401)

    with pytest.raises(httpx.HTTPStatusError):
        asyncio.run(search_game("Neon White"))
