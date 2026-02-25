"""Spider de crawling em escala usando Scrapling."""
from __future__ import annotations

import asyncio
import logging
from typing import AsyncGenerator

from scrapling.fetchers import PlayWrightFetcher

logger = logging.getLogger(__name__)


class PikpakSpider:
    """Spider assíncrono: recebe URLs, extrai magnet/ed2k links e retorna."""

    MAGNET_CSS = 'a[href^="magnet:"]'
    ED2K_CSS   = 'a[href^="ed2k://"]'

    def __init__(self, concurrency: int = 3):
        self.concurrency = concurrency
        self._fetcher = PlayWrightFetcher(auto_match=True)
        self._sem = asyncio.Semaphore(concurrency)

    async def scrape(self, urls: list[str]) -> AsyncGenerator[dict, None]:
        """Itera sobre URLs e yield de cada link encontrado."""
        tasks = [self._process(url) for url in urls]
        for coro in asyncio.as_completed(tasks):
            results = await coro
            for r in results:
                yield r

    async def _process(self, url: str) -> list[dict]:
        async with self._sem:
            try:
                page = self._fetcher.fetch(url)
                links = []
                for el in page.css(self.MAGNET_CSS):
                    links.append({"type": "magnet", "url": url, "link": el.attrib["href"]})
                for el in page.css(self.ED2K_CSS):
                    links.append({"type": "ed2k", "url": url, "link": el.attrib["href"]})
                return links
            except Exception as exc:
                logger.error("Erro ao processar %s: %s", url, exc)
                return []
