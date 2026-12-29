"""Small HTTP GET client shared by the API tasks."""
import json
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def get_json(url: str, timeout: float = 20):
    request = Request(url, headers={
        "Accept": "application/json",
        "User-Agent": "AccuKnox-assessment-demo/1.0",
    })
    try:
        with urlopen(request, timeout=timeout) as response:
            return json.load(response)
    except HTTPError as exc:
        raise ValueError(f"API returned HTTP {exc.code}") from exc
    except (URLError, TimeoutError) as exc:
        raise ValueError(f"API request failed: {exc}") from exc
    except (json.JSONDecodeError, UnicodeError) as exc:
        raise ValueError("API response is not valid JSON") from exc
