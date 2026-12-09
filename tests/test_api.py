from unittest.mock import AsyncMock, MagicMock, patch
import httpx
import pytest
import asyncio
from api.api import search_game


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


def test_search_game_found_returns_id(monkeypatch):
    monkeypatch.setenv("ITAD_API_KEY", "test-key-123")
    mock_response = _make_mock_response(
        {"found": True, "game": {"id": "018d937f-test-id", "title": "Neon White"}}
    )

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response

    mock_client_cls = MagicMock()
    mock_client_cls.return_value.__aenter__.return_value = mock_client
    mock_client_cls.return_value.__aexit__.return_value = None

    with patch("api.api.httpx.AsyncClient", mock_client_cls):
        game_id = asyncio.run(search_game("Neon White"))

    assert game_id == "018d937f-test-id"
    mock_client.get.assert_awaited_once_with(
        "https://api.isthereanydeal.com/games/lookup/v1",
        headers={"ITAD-API-Key": "test-key-123", "Accept": "application/json"},
        params={"title": "Neon White"},
    )


def test_search_game_not_found_returns_none(capsys, monkeypatch):
    monkeypatch.setenv("ITAD_API_KEY", "test-key-123")
    mock_response = _make_mock_response({"found": False})

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response

    mock_client_cls = MagicMock()
    mock_client_cls.return_value.__aenter__.return_value = mock_client
    mock_client_cls.return_value.__aexit__.return_value = None

    with patch("api.api.httpx.AsyncClient", mock_client_cls):
        game_id = asyncio.run(search_game("Nonexistent Game"))

    captured = capsys.readouterr()
    assert game_id is None
    assert "Nonexistent Game was not found on IsThereAnyDeal." in captured.out


def test_search_game_http_error_raises(monkeypatch):
    monkeypatch.setenv("ITAD_API_KEY", "test-key-123")
    mock_response = _make_mock_response({}, status_code=401)

    mock_client = AsyncMock()
    mock_client.get.return_value = mock_response

    mock_client_cls = MagicMock()
    mock_client_cls.return_value.__aenter__.return_value = mock_client
    mock_client_cls.return_value.__aexit__.return_value = None

    with patch("api.api.httpx.AsyncClient", mock_client_cls):
        with pytest.raises(httpx.HTTPStatusError):
            asyncio.run(search_game("Neon White"))