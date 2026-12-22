from unittest.mock import MagicMock
import httpx


def make_mock_response(json_data: dict, status_code: int = 200) -> MagicMock:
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
