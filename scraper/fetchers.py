"""Wrappers sobre os fetchers do Scrapling."""
from __future__ import annotations

import os
from scrapling.fetchers import Fetcher, StealthyFetcher, PlaywrightFetcher

MODE = os.environ.get("FETCHER_MODE", "stealth").lower()


def get_page(url: str, **kwargs):
    """Busca uma página usando o fetcher configurado via FETCHER_MODE.

    Modes:
        http    – Fetcher (curl-impersonate, sem browser)
        stealth – StealthyFetcher (Camoufox, bypassa Cloudflare)
        dynamic – PlaywrightFetcher (Playwright completo)
    """
    if MODE == "http":
        return Fetcher(auto_match=True).get(url, **kwargs)
    elif MODE == "dynamic":
        return PlaywrightFetcher(auto_match=True).fetch(url, **kwargs)
    else:  # stealth (default)
        return StealthyFetcher(auto_match=True).fetch(url, **kwargs)


async def get_page_async(url: str, **kwargs):
    """Versão assíncrona – usa PlaywrightFetcher (suporta async nativo)."""
    return PlaywrightFetcher(auto_match=True).fetch(url, **kwargs)
