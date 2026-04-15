from app.database import SessionLocal
from app.services.scraper_service import scrape_all_products


if __name__ == "__main__":
    db = SessionLocal()
    try:
        results = scrape_all_products(db)
        print(f"Scraping concluido. Coletas realizadas: {len(results)}")
    finally:
        db.close()
