"""
IMDb Review Scraper - Integrated with Movie ID Finder
Esta versión busca automáticamente los IDs de IMDb antes de scrapear las reseñas.
"""

import pandas as pd
import json
import os
from datetime import datetime
from movie_id_finder import find_multiple_movies, save_results_json
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import time


def setup_driver(headless=False):
    """Setup Chrome driver with anti-detection settings"""
    service = Service(ChromeDriverManager().install())
    options = webdriver.ChromeOptions()
    
    # Add user agent to appear like a real browser
    options.add_argument('--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
    
    if headless:
        options.add_argument('--headless')
    
    options.add_argument('--no-sandbox')
    options.add_argument('--disable-dev-shm-usage')
    options.add_argument('--disable-blink-features=AutomationControlled')
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(service=service, options=options)
    
    # Execute CDP commands to avoid detection
    driver.execute_cdp_cmd('Network.setUserAgentOverride', {
        "userAgent": 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
    })
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver


def scrape_movie_reviews(movie_info, max_reviews=500, headless=False):
    """
    Scrape reviews from a single movie
    
    Args:
        movie_info (dict): Dictionary with 'title', 'year', 'imdb_id', 'url'
        max_reviews (int): Maximum number of reviews to scrape
        headless (bool): Run browser in headless mode
    
    Returns:
        pd.DataFrame: DataFrame with scraped reviews
    """
    
    title = movie_info['title']
    year = movie_info['year']
    imdb_id = movie_info['imdb_id']
    imdb_url = movie_info['url']
    
    print(f"\n{'='*60}")
    print(f"Scraping: {title} ({year})")
    print(f"IMDb ID: {imdb_id}")
    print(f"URL: {imdb_url}")
    print(f"{'='*60}")
    
    if not imdb_id or not imdb_url:
        print("✗ No se encontró ID de IMDb. Saltando...")
        return pd.DataFrame()
    
    driver = setup_driver(headless=headless)
    
    # Build review URL
    review_url = imdb_url.rstrip('/') + '/reviews/'
    
    try:
        driver.get(review_url)
        time.sleep(5)
        
        # Check if we got blocked
        if "403" in driver.title or "Forbidden" in driver.title:
            print(f"✗ Error 403: IMDb bloqueó el acceso")
            return pd.DataFrame()
        
        print(f"✓ Página cargada: {review_url}")
        print(f"  Título: {driver.title}")
        
        # Try to click "Load More" button multiple times to load enough reviews
        load_more_clicks = 0
        max_clicks = int(max_reviews / 25) + 2  # Each click loads ~25 reviews
        
        print(f"  Intentando cargar más reseñas (hasta {max_reviews})...")
        
        while load_more_clicks < max_clicks:
            try:
                # Scroll to bottom to trigger load more button
                driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(1.5)
                
                # Try different possible selectors for the load more button
                button_found = False
                
                # Selectors for "Load More" / "See More" button on IMDb
                selectors = [
                    # Try the specific class first - look for the text element and go to parent button
                    "//*[contains(@class, 'ipc-see-more__text')]/ancestor::button",
                    "//*[contains(@class, 'ipc-see-more__text')]/parent::*",
                    "//button[contains(@class, 'ipc-see-more') and contains(@class, 'chained-see-more-button')]",
                    "//button[contains(@class, 'ipc-see-more')]",
                    "//button[contains(@class, 'ipc-btn')]",
                    "//button[contains(text(), 'Load More')]",
                    "//button[contains(text(), 'more')]",
                    "//button[contains(text(), '25 more')]",
                    "//a[contains(text(), 'See all')]",
                    "//button[contains(text(), 'See all')]",
                ]
                
                for selector in selectors:
                    try:
                        button = WebDriverWait(driver, 3).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                        driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", button)
                        time.sleep(1)
                        
                        try:
                            button.click()
                        except:
                            driver.execute_script("arguments[0].click();", button)
                        
                        load_more_clicks += 1
                        button_found = True
                        print(f"  ✓ Clic #{load_more_clicks} en 'Load More'", end='\r')
                        time.sleep(2)  # Wait for content to load
                        break
                    except:
                        continue
                
                if not button_found:
                    print(f"\n  No se encontró más botón 'Load More' después de {load_more_clicks} clics")
                    break
                    
            except Exception as e:
                print(f"\n  Fin de reseñas disponibles (clicks: {load_more_clicks})")
                break
        
        print(f"\n  ✓ Completados {load_more_clicks} clics en 'Load More'")
        
        # One final scroll to make sure everything is loaded
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
        time.sleep(2)
        
        # Scrape all visible reviews
        print(f"\n✓ Extrayendo reseñas...")
        
        reviews_data = []
        
        try:
            review_containers = driver.find_elements(By.CSS_SELECTOR, "article")
            if len(review_containers) == 0:
                review_containers = driver.find_elements(By.CSS_SELECTOR, "div.review-container")
            print(f"  Encontrados {len(review_containers)} contenedores de reseñas")
        except:
            review_containers = []
        
        for idx, review in enumerate(review_containers):
            if idx >= max_reviews:
                break
                
            try:
                review_data = {}
                
                # Extract title
                try:
                    title_selectors = [
                        "h3",
                        "a.title",
                        "[data-testid='review-title']",
                        "span.title",
                        "[class*='title']"
                    ]
                    title_text = None
                    for sel in title_selectors:
                        try:
                            title_text = review.find_element(By.CSS_SELECTOR, sel).text
                            if title_text:
                                break
                        except:
                            continue
                    review_data['Review_title'] = title_text if title_text else "Sin título"
                except:
                    review_data['Review_title'] = "Sin título"
                
                # Extract rating
                try:
                    rating_selectors = [
                        "[class*='rating']",
                        ".rating-other-user-rating",
                        "[data-testid='review-rating']",
                        "span[class*='rating']"
                    ]
                    rating = None
                    for sel in rating_selectors:
                        try:
                            rating = review.find_element(By.CSS_SELECTOR, sel).text
                            if rating:
                                break
                        except:
                            continue
                    review_data['Review_rating'] = rating if rating else "N/A"
                except:
                    review_data['Review_rating'] = "N/A"
                
                # Extract content
                try:
                    content_selectors = [
                        "div.content",
                        "div.text",
                        "[data-testid='review-overflow']",
                        "div[class*='reviewText']",
                        "div[class*='content']"
                    ]
                    content = None
                    for sel in content_selectors:
                        try:
                            elem = review.find_element(By.CSS_SELECTOR, sel)
                            content = elem.text or elem.get_attribute('textContent')
                            if content:
                                break
                        except:
                            continue
                    if not content:
                        content = review.text
                    review_data['Review_body'] = content if content else ""
                except:
                    review_data['Review_body'] = ""
                
                # Extract date
                try:
                    date_selectors = [
                        ".review-date",
                        "[data-testid='review-date']",
                        "span[class*='date']",
                        "time"
                    ]
                    date = None
                    for sel in date_selectors:
                        try:
                            date = review.find_element(By.CSS_SELECTOR, sel).text
                            if date:
                                break
                        except:
                            continue
                    review_data['Review_date'] = date if date else "N/A"
                except:
                    review_data['Review_date'] = "N/A"
                
                # Extract username
                try:
                    user_selectors = [
                        ".display-name-link",
                        "[data-testid='author-link']",
                        "a[href*='/user/']",
                        "span[class*='author']"
                    ]
                    username = None
                    for sel in user_selectors:
                        try:
                            username = review.find_element(By.CSS_SELECTOR, sel).text
                            if username:
                                break
                        except:
                            continue
                    review_data['User_name'] = username if username else "Anonymous"
                except:
                    review_data['User_name'] = "Anonymous"
                
                # Add movie metadata
                if review_data.get('Review_title') != "Sin título" or len(review_data.get('Review_body', '')) > 20:
                    review_data['Movie_name'] = title
                    review_data['Movie_year'] = year
                    review_data['imdb_id'] = imdb_id
                    reviews_data.append(review_data)
                    
            except Exception as e:
                continue
        
        print(f"✓ {len(reviews_data)} reseñas extraídas")
        
        # Create DataFrame
        if reviews_data:
            df = pd.DataFrame(reviews_data)
        else:
            df = pd.DataFrame(columns=['User_name', 'Review_title', 'Review_rating', 
                                      'Review_date', 'Review_body', 'Movie_name', 
                                      'Movie_year', 'imdb_id'])
        
        return df
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
        return pd.DataFrame()
    
    finally:
        driver.quit()


def main():
    print("=" * 70)
    print("SCRAPER INTEGRADO DE RESEÑAS DE IMDb")
    print("Estudio del 'Hype Bias' - 10 películas (2015-2024)")
    print("=" * 70)
    
    # 10 películas para estudiar el "Hype Bias"
    hype_movies = [
        {"title": "Oppenheimer", "year": 2023},
        {"title": "Barbie", "year": 2023},
        {"title": "Avengers: Endgame", "year": 2019},
        {"title": "The Batman", "year": 2022},
        {"title": "Dune: Part One", "year": 2021},
        {"title": "Star Wars: The Last Jedi", "year": 2017},
        {"title": "Joker", "year": 2019},
        {"title": "Spider-Man: No Way Home", "year": 2021},
        {"title": "Black Panther", "year": 2018},
        {"title": "Tenet", "year": 2020},
    ]
    
    # Create output directories
    os.makedirs('PR2/data/movie_ids', exist_ok=True)
    os.makedirs('PR2/data/reviews', exist_ok=True)
    
    # Step 1: Find IMDb IDs for all movies
    print("\n" + "="*70)
    print("PASO 1: BÚSQUEDA DE IDs DE IMDb")
    print("="*70)
    
    movie_ids = find_multiple_movies(hype_movies, headless=False)
    
    # Save movie IDs
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    ids_file = f'PR2/data/movie_ids/movie_ids_{timestamp}.json'
    save_results_json(movie_ids, ids_file)
    
    # Step 2: Scrape reviews for each movie
    print("\n" + "="*70)
    print("PASO 2: SCRAPING DE RESEÑAS")
    print("="*70)
    
    all_reviews = []
    scraping_summary = []
    
    for movie_info in movie_ids:
        if not movie_info['imdb_id']:
            print(f"\n✗ Saltando {movie_info['title']} - No se encontró ID")
            scraping_summary.append({
                'movie': movie_info['title'],
                'year': movie_info['year'],
                'reviews': 0,
                'status': 'ID no encontrado'
            })
            continue
        
        # Scrape reviews (limit to 250 per movie)
        df = scrape_movie_reviews(movie_info, max_reviews=250, headless=False)
        
        # Save individual movie file
        if len(df) > 0:
            safe_title = movie_info['title'].replace(' ', '_').replace(':', '')
            output_file = f"PR2/data/reviews/{safe_title}_{movie_info['year']}.csv"
            df.to_csv(output_file, index=False)
            print(f"✓ Guardado: {output_file}")
            all_reviews.append(df)
            
            scraping_summary.append({
                'movie': movie_info['title'],
                'year': movie_info['year'],
                'imdb_id': movie_info['imdb_id'],
                'reviews': len(df),
                'file': output_file,
                'status': 'Exitoso'
            })
        else:
            scraping_summary.append({
                'movie': movie_info['title'],
                'year': movie_info['year'],
                'imdb_id': movie_info['imdb_id'],
                'reviews': 0,
                'status': 'Sin reseñas'
            })
        
        # Be polite with IMDb servers
        time.sleep(3)
    
    # Combine all reviews into one file
    if all_reviews:
        combined_df = pd.concat(all_reviews, ignore_index=True)
        combined_file = f'PR2/data/reviews/all_reviews_{timestamp}.csv'
        combined_df.to_csv(combined_file, index=False)
        print(f"\n✓ Todas las reseñas combinadas guardadas en: {combined_file}")
    
    # Save scraping summary
    summary_file = f'PR2/data/scraping_summary_{timestamp}.json'
    with open(summary_file, 'w', encoding='utf-8') as f:
        json.dump(scraping_summary, f, indent=2, ensure_ascii=False)
    
    # Print final summary
    print("\n" + "=" * 70)
    print("RESUMEN FINAL")
    print("=" * 70)
    
    total_reviews = sum(s['reviews'] for s in scraping_summary)
    successful = sum(1 for s in scraping_summary if s['reviews'] > 0)
    
    print(f"\nPelículas procesadas: {len(scraping_summary)}")
    print(f"Scraping exitoso: {successful}/{len(scraping_summary)}")
    print(f"Total de reseñas: {total_reviews}")
    
    print("\nDetalle por película:")
    for s in scraping_summary:
        status_icon = "✓" if s['reviews'] > 0 else "✗"
        print(f"\n{status_icon} {s['movie']} ({s['year']})")
        print(f"   Reseñas: {s['reviews']}")
        print(f"   Estado: {s['status']}")
        if 'imdb_id' in s:
            print(f"   IMDb ID: {s['imdb_id']}")
    
    print("\n" + "=" * 70)
    print("✅ PROCESO COMPLETADO")
    print("=" * 70)
    print(f"\nArchivos generados:")
    print(f"  • IDs de películas: {ids_file}")
    print(f"  • Resumen: {summary_file}")
    if all_reviews:
        print(f"  • Reseñas combinadas: {combined_file}")
    print(f"  • Reseñas individuales: PR2/data/reviews/")


if __name__ == '__main__':
    main()
