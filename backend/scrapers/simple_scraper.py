from __future__ import annotations

import os
import re
from urllib.parse import urlparse
from decimal import Decimal, InvalidOperation

import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

REQUEST_TIMEOUT_SECONDS = int(os.getenv("REQUEST_TIMEOUT_SECONDS", "10"))
USER_AGENT = os.getenv(
    "USER_AGENT",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
)

PRICE_PATTERN = re.compile(r"(?<!\d)(?:R\$\s*)?\d{1,3}(?:\.\d{3})*(?:,\d{2})?(?!\d)")

DOMAIN_SELECTORS: dict[str, list[tuple[str, str | None]]] = {
    "mercadolivre.com.br": [
        ("meta[itemprop='price']", "content"),
        ("span.andes-money-amount__fraction", None),
        ("span.price-tag-fraction", None),
    ],
    "amazon.com.br": [
        ("span.a-price span.a-offscreen", None),
        ("span#priceblock_ourprice", None),
        ("span#priceblock_dealprice", None),
        ("span#corePrice_feature_div span.a-offscreen", None),
    ],
}


class ScraperError(Exception):
    pass


def parse_price(raw_value: str) -> float:
    normalized = raw_value.replace("R$", "").strip().replace(".", "").replace(",", ".")
    try:
        return float(Decimal(normalized))
    except (InvalidOperation, ValueError) as exc:
        raise ScraperError(f"Nao foi possivel converter valor de preco: {raw_value}") from exc


def _extract_domain(url: str) -> str:
    host = urlparse(url).netloc.lower()
    if host.startswith("www."):
        return host[4:]
    return host


def _parse_candidate(candidate: str) -> float | None:
    match = PRICE_PATTERN.search(candidate)
    if not match:
        return None

    try:
        return parse_price(match.group(0))
    except ScraperError:
        return None


def _extract_price_by_domain(soup: BeautifulSoup, domain: str) -> float | None:
    selectors = DOMAIN_SELECTORS.get(domain, [])
    for selector, attribute in selectors:
        element = soup.select_one(selector)
        if not element:
            continue

        raw_value = (element.get(attribute, "") if attribute else element.get_text(" ", strip=True)).strip()
        if not raw_value:
            continue

        parsed = _parse_candidate(raw_value)
        if parsed is not None:
            return parsed

    return None


def extract_price_from_html(url: str, html: str) -> float:
    soup = BeautifulSoup(html, "html.parser")
    domain = _extract_domain(url)

    domain_price = _extract_price_by_domain(soup=soup, domain=domain)
    if domain_price is not None:
        return domain_price

    text = soup.get_text(" ", strip=True)
    fallback = _parse_candidate(text)
    if fallback is not None:
        return fallback

    raise ScraperError("Nenhum preco compativel com padrao BR encontrado na pagina")


def fetch_price_from_url(url: str) -> float:
    headers = {"User-Agent": USER_AGENT}

    try:
        response = requests.get(url, timeout=REQUEST_TIMEOUT_SECONDS, headers=headers)
        response.raise_for_status()
    except requests.RequestException as exc:
        raise ScraperError(f"Falha ao acessar URL: {exc}") from exc

    return extract_price_from_html(url=url, html=response.text)
