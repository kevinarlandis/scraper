import requests
from bs4 import BeautifulSoup
import pandas as pd
import re
from urllib.parse import urlparse

# Configuration des sélecteurs CSS pour chaque site
SITE_CONFIG = {
    "books.toscrape.com": {
        "product_selector": "article.product_pod",
        "title_selector": "h3 a",
        "price_selector": "p.price_color",
        "price_pattern": r"£([\d,]+\.\d{2})",  # Exemple : £51.77
    },
    "amazon.fr": {
        "product_selector": "div.data-component-type-s-product-card",  # À ajuster selon la page
        "title_selector": "h2 a",
        "price_selector": "span.a-price-whole",
        "price_pattern": r"([\d,]+\.\d{2})",  # Exemple : 51,77
    },
    "cdiscount.com": {
        "product_selector": "div.prdtBILInf",
        "title_selector": "h3.prdtTitle",
        "price_selector": "span.prc",
        "price_pattern": r"([\d,]+\.\d{2})",  # Exemple : 51,77 €
    },
    "fnac.com": {
        "product_selector": "article.ProductGridItem",
        "title_selector": "h3.ProductTitle-title",
        "price_selector": "span.Price-block",
        "price_pattern": r"([\d,]+\.\d{2})",  # Exemple : 51,77 €
    },
}

# User-Agent pour simuler un navigateur
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def detect_site(url):
    """Détecte le site à partir de l'URL."""
    domain = urlparse(url).netloc
    for site in SITE_CONFIG:
        if site in domain:
            return site
    return None

def clean_price(price_text, site):
    """Nettoie le texte du prix selon le site."""
    if not price_text:
        return None

    # Supprime les symboles monétaires et les espaces
    price_text = re.sub(r'[^\d,.]', '', price_text.strip())

    # Remplace les virgules par des points pour les nombres décimaux (sauf pour les milliers)
    if ',' in price_text and '.' in price_text:
        # Cas où la virgule est utilisée pour les milliers (ex: 1,000.50)
        price_text = price_text.replace(',', '')
    else:
        # Cas où la virgule est utilisée pour les décimales (ex: 10,50)
        price_text = price_text.replace(',', '.')

    try:
        return float(price_text)
    except ValueError:
        print(f"Impossible de convertir le prix : '{price_text}'")
        return None

def scrape_site(url, max_pages=1):
    """Scrape les produits d'un site e-commerce."""
    site = detect_site(url)
    if not site:
        print(f"Site non supporté : {url}")
        return pd.DataFrame()

    config = SITE_CONFIG[site]
    products = []

    for page in range(1, max_pages + 1):
        current_url = url if page == 1 else url.replace(f"page-{page-1}", f"page-{page}")
        print(f"\nScraping de la page : {current_url}")

        try:
            response = requests.get(current_url, headers=HEADERS)
            response.raise_for_status()
            soup = BeautifulSoup(response.text, 'html.parser')

            product_elements = soup.select(config["product_selector"])
            if not product_elements:
                print(f"Aucun produit trouvé sur {current_url}. Vérifie les sélecteurs CSS.")
                continue

            for product in product_elements:
                try:
                    title_element = product.select_one(config["title_selector"])
                    title = title_element.get_text(strip=True) if title_element else "Titre non trouvé"

                    price_element = product.select_one(config["price_selector"])
                    if price_element:
                        price_text = price_element.get_text(strip=True)
                        print(f"Texte brut du prix : '{price_text}'")

                        # Extraction du prix avec une expression régulière
                        match = re.search(config["price_pattern"], price_text)
                        if match:
                            price = float(match.group(1).replace(',', '.'))
                            products.append({'title': title, 'price': price, 'page': page, 'site': site})
                        else:
                            print(f"Format de prix non reconnu : '{price_text}'")
                    else:
                        print(f"Éléments de prix non trouvés pour le produit : {title}")

                except Exception as e:
                    print(f"Erreur lors de l'extraction d'un produit : {e}")

        except requests.exceptions.RequestException as e:
            print(f"Erreur lors de la requête pour {current_url} : {e}")

    if not products:
        print("\nAucune donnée scrapée. Vérifie l'URL et les sélecteurs CSS.")
        return pd.DataFrame()
    else:
        return pd.DataFrame(products)

# Test du script
if __name__ == "__main__":
    # Exemple d'URLs à tester
    test_urls = {
        "books.toscrape.com": "http://books.toscrape.com/catalogue/page-1.html",
        # "amazon.fr": "https://www.amazon.fr/s?k=livres",  # À décommenter pour tester Amazon
        # "cdiscount.com": "https://www.cdiscount.com/livres",  # À décommenter pour tester Cdiscount
    }

    for site, url in test_urls.items():
        print(f"\n=== Scraping du site : {site} ===")
        df = scrape_site(url, max_pages=1)
        print(f"\nRésultat pour {site} :")
        print(df.head())