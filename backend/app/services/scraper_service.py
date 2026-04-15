from datetime import UTC, datetime

from sqlalchemy.orm import Session

from app import models
from scrapers.simple_scraper import ScraperError, fetch_price_from_url


class ProductNotFoundError(Exception):
    pass


def scrape_product_price(db: Session, product_id: int) -> models.PriceHistory:
    product = db.get(models.Product, product_id)
    if not product:
        raise ProductNotFoundError(f"Produto {product_id} nao encontrado")

    price = fetch_price_from_url(product.url)
    product.current_price = price

    price_history = models.PriceHistory(
        product_id=product.id,
        price=price,
        collected_at=datetime.now(UTC),
    )
    db.add(price_history)
    db.add(product)
    db.commit()
    db.refresh(price_history)

    return price_history


def scrape_all_products(db: Session) -> list[models.PriceHistory]:
    products = db.query(models.Product).all()
    collected: list[models.PriceHistory] = []

    for product in products:
        try:
            collected.append(scrape_product_price(db=db, product_id=product.id))
        except (ProductNotFoundError, ScraperError):
            continue

    return collected
