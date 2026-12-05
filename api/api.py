import asyncio
import re
import os
import httpx
from decimal import Decimal
from urllib.parse import quote_plus
from playwright.async_api import async_playwright
from configs.site_configs import (loaded, kinguin)
from difflib import SequenceMatcher
from dotenv import load_dotenv
load_dotenv()

#gets game and game id from ITAD
async def search_game(game_title):
    ITAD_API_KEY = os.getenv("ITAD_API_KEY")
    BASE_URL = "https://api.isthereanydeal.com"

    headers = {
        "ITAD-API-Key": ITAD_API_KEY,
        "Accept": "application/json",
    }
    params = {
        "title": game_title
    }

    async with httpx.AsyncClient() as client:
        response = await client.get(
            f"{BASE_URL}/games/lookup/v1",
            headers=headers,
            params=params
        )
        response.raise_for_status()
        data = response.json()

    if not data["found"]:
        print(f"{game_title} was not found on IsThereAnyDeal.")
        return None
    return data["game"]["id"]

#gets current lows and historical lows from the api
async def get_game_prices(game_id):
    ITAD_API_KEY = os.getenv("ITAD_API_KEY")
    BASE_URL = "https://api.isthereanydeal.com"

    headers = {
        "ITAD-API-Key": ITAD_API_KEY,
        "Accept": "application/json",
    }
    params = {
        "country" : "US"
    }
    async with httpx.AsyncClient() as client:
        response = await client.post(
            f"{BASE_URL}/games/overview/v2",
            headers=headers,
            params=params,
            json=[game_id]
        )
        response.raise_for_status()
        data = response.json()

    prices = data.get("prices", [])
    if not prices:
        return None

    entry = prices[0]
    current = entry.get("current") or {}
    lowest = entry.get("lowest") or {}

    return {
        "current_price": (current.get("price") or {}).get("amount"),
        "current_shop": (current.get("shop") or {}).get("name"),
        "historical_low": (lowest.get("price") or {}).get("amount"),
        "historical_low_shop": (lowest.get("shop") or {}).get("name"),
    }