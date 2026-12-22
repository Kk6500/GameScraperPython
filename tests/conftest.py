from unittest.mock import AsyncMock, MagicMock, patch
import pytest


@pytest.fixture
def mock_async_client():
    mock_client = AsyncMock()
    mock_client_cls = MagicMock()
    mock_client_cls.return_value.__aenter__.return_value = mock_client
    mock_client_cls.return_value.__aexit__.return_value = None

    with patch("api.api.httpx.AsyncClient", mock_client_cls):
        yield mock_client