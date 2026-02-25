"""Entrypoint CLI do PikpakDynamic.

Uso:
    python main.py --url https://exemplo.com/lista-de-torrents
    python main.py --link "magnet:?xt=urn:..."
    python main.py --urls urls.txt   # arquivo com uma URL por linha
"""
from __future__ import annotations

import asyncio
import argparse
import logging
import os

from dotenv import load_dotenv

from pikpak_client import PikPakClient
from scraper.fetchers import get_page
from scraper.parser import PageParser
from scraper.spider import PikpakSpider

load_dotenv()
logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
logger = logging.getLogger(__name__)


async def run(args):
    pikpak = PikPakClient(
        username=os.environ["PIKPAK_EMAIL"],
        password=os.environ["PIKPAK_PASSWORD"],
        offline_path=os.environ.get("PIKPAK_OFFLINE_PATH", ""),
    )
    await pikpak.login()

    links: list[str] = []

    if args.link:
        links.append(args.link)

    if args.url:
        page = get_page(args.url)
        parser = PageParser(page)
        links += [h for h in parser.links() if h.startswith(("magnet:", "ed2k://"))]
        logger.info("%d links encontrados em %s", len(links), args.url)

    if args.urls:
        with open(args.urls) as f:
            urls = [l.strip() for l in f if l.strip()]
        spider = PikpakSpider(concurrency=3)
        async for item in spider.scrape(urls):
            links.append(item["link"])

    if not links:
        logger.warning("Nenhum link encontrado.")
        return

    logger.info("Enviando %d link(s) pro PikPak...", len(links))
    for link in links:
        try:
            task = await pikpak.offline_download(link)
            task_id = task.get("task", {}).get("id") or task.get("id")
            logger.info("[%s] Download iniciado (task %s)", link[:60], task_id)
            file_id, file_name = await pikpak.wait_for_task(task_id)
            share_url = await pikpak.create_share(file_id)
            print(f"✅ {file_name}\n   {share_url}")
        except Exception as exc:
            logger.error("❌ %s — %s", link[:60], exc)

    await pikpak.close()


def main():
    ap = argparse.ArgumentParser(description="PikpakDynamic — scraper + PikPak offline download")
    ap.add_argument("--url",  help="URL de uma página para raspar links")
    ap.add_argument("--urls", help="Arquivo .txt com uma URL por linha")
    ap.add_argument("--link", help="Magnet/ed2k/URL direto para enviar ao PikPak")
    asyncio.run(run(ap.parse_args()))


if __name__ == "__main__":
    main()
