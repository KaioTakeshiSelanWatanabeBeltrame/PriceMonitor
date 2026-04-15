import pytest

from scrapers.simple_scraper import ScraperError, extract_price_from_html, parse_price


@pytest.mark.parametrize(
    ("raw", "expected"),
    [
        ("R$ 1.299,90", 1299.90),
        ("2.499,00", 2499.00),
        ("R$99,99", 99.99),
    ],
)
def test_parse_price_success(raw: str, expected: float) -> None:
    assert parse_price(raw) == expected


def test_extract_price_mercadolivre_from_meta_tag() -> None:
    html = """
    <html>
      <head>
        <meta itemprop='price' content='R$ 3.399,00' />
      </head>
      <body></body>
    </html>
    """

    result = extract_price_from_html(url="https://www.mercadolivre.com.br/produto", html=html)

    assert result == 3399.00


def test_extract_price_amazon_from_offscreen_span() -> None:
    html = """
    <html>
      <body>
        <span class='a-price'>
          <span class='a-offscreen'>R$ 749,90</span>
        </span>
      </body>
    </html>
    """

    result = extract_price_from_html(url="https://www.amazon.com.br/dp/123", html=html)

    assert result == 749.90


def test_extract_price_uses_generic_fallback_for_unknown_domain() -> None:
    html = "<html><body><h1>Oferta especial por R$ 1.111,11 hoje</h1></body></html>"

    result = extract_price_from_html(url="https://loja-exemplo.com/produto", html=html)

    assert result == 1111.11


def test_extract_price_raises_when_no_match() -> None:
    html = "<html><body><h1>Produto indisponivel</h1></body></html>"

    with pytest.raises(ScraperError):
        extract_price_from_html(url="https://www.amazon.com.br/dp/123", html=html)
