from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db
from app.services.scraper_service import ProductNotFoundError, scrape_product_price
from scrapers.simple_scraper import ScraperError

router = APIRouter(prefix="/products", tags=["products"])


@router.post("", response_model=schemas.ProductResponse, status_code=status.HTTP_201_CREATED)
def create_product(payload: schemas.ProductCreate, db: Session = Depends(get_db)) -> models.Product:
    existing = db.query(models.Product).filter(models.Product.url == str(payload.url)).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Produto com esta URL ja existe")

    product = models.Product(name=payload.name, url=str(payload.url))
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.get("", response_model=list[schemas.ProductResponse])
def list_products(db: Session = Depends(get_db)) -> list[models.Product]:
    return db.query(models.Product).order_by(models.Product.created_at.desc()).all()


@router.get("/{product_id}", response_model=schemas.ProductResponse)
def get_product(product_id: int, db: Session = Depends(get_db)) -> models.Product:
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produto nao encontrado")
    return product


@router.get("/{product_id}/history", response_model=schemas.ProductWithHistory)
def get_product_with_history(product_id: int, db: Session = Depends(get_db)) -> schemas.ProductWithHistory:
    product = db.get(models.Product, product_id)
    if not product:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Produto nao encontrado")

    history = (
        db.query(models.PriceHistory)
        .filter(models.PriceHistory.product_id == product_id)
        .order_by(models.PriceHistory.collected_at.desc())
        .all()
    )
    return schemas.ProductWithHistory(product=product, history=history)


@router.post("/{product_id}/scrape", response_model=schemas.ScrapeResult)
def scrape_product(product_id: int, db: Session = Depends(get_db)) -> schemas.ScrapeResult:
    try:
        result = scrape_product_price(db=db, product_id=product_id)
    except ProductNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ScraperError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    return schemas.ScrapeResult(
        product_id=result.product_id,
        price=result.price,
        collected_at=result.collected_at,
    )
