# PikpakDynamic

Scraper adaptativo para PikPak usando [Scrapling](https://github.com/D4Vinci/Scrapling).

## Funcionalidades

- `Fetcher` — requisições HTTP stealth (curl-impersonate, sem browser)
- `StealthyFetcher` — Chromium headless com bypass de Cloudflare
- `DynamicFetcher` — Playwright completo para sites com JS pesado
- Parser adaptativo: relocaliza elementos mesmo quando o layout muda
- Suporte a magnet links, ed2k e URLs diretas

## Estrutura

```
PikpakDynamic/
├── scraper/
│   ├── __init__.py
│   ├── fetchers.py      # Fetcher / StealthyFetcher / DynamicFetcher
│   ├── parser.py        # Parser adaptativo (CSS, XPath, texto)
│   └── spider.py        # Spider de crawling em escala
├── pikpak_client.py     # Cliente PikPak (offline download + share)
├── main.py              # Entrypoint CLI
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## Setup

```bash
cp .env.example .env
pip install -r requirements.txt
scrapling install          # instala browsers (Camoufox + Playwright)
python main.py --url "https://exemplo.com/filme"
```

## Variáveis de ambiente

| Variável | Descrição |
|---|---|
| `PIKPAK_EMAIL` | Email da conta PikPak |
| `PIKPAK_PASSWORD` | Senha da conta PikPak |
| `PIKPAK_OFFLINE_PATH` | Pasta de destino no PikPak (opcional) |
| `FETCHER_MODE` | `http` / `stealth` / `dynamic` (default: `stealth`) |
