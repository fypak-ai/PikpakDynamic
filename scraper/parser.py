"""Parser adaptativo sobre a resposta do Scrapling."""
from __future__ import annotations

from scrapling import Selector


class PageParser:
    """Wraps um Selector do Scrapling e expoe helpers de extracao."""

    def __init__(self, page):
        # page pode ser um Selector ja pronto ou uma string HTML
        if isinstance(page, str):
            self.adaptor = Selector(page, auto_match=True)
        else:
            self.adaptor = page  # Scrapling fetchers ja retornam Selector

    def css(self, selector: str, auto_save: bool = False):
        """Busca por seletor CSS. auto_save=True salva fingerprint para adaptive matching."""
        return self.adaptor.css(selector, auto_save=auto_save)

    def xpath(self, query: str):
        """Busca por XPath."""
        return self.adaptor.xpath(query)

    def find_text(self, text: str):
        """Localiza elemento pelo texto visivel."""
        return self.adaptor.find(text=text)

    def links(self) -> list[str]:
        """Retorna todos os hrefs da pagina."""
        return [a.attrib.get("href", "") for a in self.adaptor.css("a")]

    def title(self) -> str:
        el = self.adaptor.css("title")
        return el.first.text if el else ""
