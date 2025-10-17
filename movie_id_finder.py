"""
IMDb Movie ID Finder
Dado un título de película y su año de estreno, obtiene el ID de IMDb y la URL oficial.
"""

import json
import time
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
import re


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


def extract_imdb_id(url):
    """Extract IMDb ID (tt#######) from URL"""
    match = re.search(r'tt\d+', url)
    return match.group(0) if match else None


def find_movie_id(title, year, headless=False):
    """
    Busca el ID de IMDb y URL para una película dada su título y año.
    
    Args:
        title (str): Título de la película
        year (int): Año de estreno
        headless (bool): Si True, ejecuta en modo headless
    
    Returns:
        dict: JSON con title, year, imdb_id, url
    """
    result = {
        "title": title,
        "year": year,
        "imdb_id": "",
        "url": ""
    }
    
    print(f"\n{'='*60}")
    print(f"Buscando: {title} ({year})")
    print(f"{'='*60}")
    
    driver = setup_driver(headless=headless)
    
    try:
        # Build search URL
        search_query = f"{title} {year}".replace(' ', '+')
        search_url = f"https://www.imdb.com/find/?q={search_query}&s=tt"
        
        print(f"URL de búsqueda: {search_url}")
        driver.get(search_url)
        time.sleep(3)
        
        # Check if we got blocked
        if "403" in driver.title or "Forbidden" in driver.title:
            print(f"✗ Error 403: IMDb bloqueó el acceso")
            return result
        
        print(f"✓ Página cargada")
        
        # Try to find the first result in the "Titles" section
        # IMDb search results can have different structures
        
        # Try modern structure first
        candidates = []
        
        try:
            # Look for list items in search results
            result_items = driver.find_elements(By.CSS_SELECTOR, "li.ipc-metadata-list-summary-item, li.find-result-item")
            
            print(f"  Encontrados {len(result_items)} resultados")
            
            for idx, item in enumerate(result_items[:5]):  # Check top 5 results
                try:
                    # Try to extract title link
                    link_elem = item.find_element(By.CSS_SELECTOR, "a.ipc-metadata-list-summary-item__t, a")
                    url = link_elem.get_attribute('href')
                    
                    if not url or 'title/tt' not in url:
                        continue
                    
                    # Extract IMDb ID
                    imdb_id = extract_imdb_id(url)
                    if not imdb_id:
                        continue
                    
                    # Clean URL
                    clean_url = f"https://www.imdb.com/title/{imdb_id}/"
                    
                    # Try to get the title text
                    try:
                        title_text = link_elem.text
                    except:
                        title_text = ""
                    
                    # Try to get the year from metadata
                    try:
                        metadata = item.text
                        year_match = re.search(r'\b(19|20)\d{2}\b', metadata)
                        found_year = int(year_match.group(0)) if year_match else None
                    except:
                        found_year = None
                    
                    # Try to get relevance indicators (votes, rating)
                    try:
                        # Look for rating or vote count
                        votes_text = item.text
                        votes_match = re.search(r'([\d,]+)\s*(?:votes|Votes)', votes_text)
                        votes = int(votes_match.group(1).replace(',', '')) if votes_match else 0
                    except:
                        votes = 0
                    
                    candidates.append({
                        'imdb_id': imdb_id,
                        'url': clean_url,
                        'title_text': title_text,
                        'year': found_year,
                        'votes': votes,
                        'index': idx
                    })
                    
                    print(f"  Candidato {idx+1}: {imdb_id} - {title_text} ({found_year}) - {votes:,} votos")
                    
                except Exception as e:
                    continue
            
        except Exception as e:
            print(f"  Error buscando resultados: {e}")
        
        # If we have candidates, select the best one
        if candidates:
            # Filter by year if we found year information
            year_matches = [c for c in candidates if c['year'] == year]
            
            if year_matches:
                # Select the one with most votes from year matches
                best = max(year_matches, key=lambda x: x['votes'])
                print(f"\n✓ Seleccionado por coincidencia de año y votos: {best['imdb_id']}")
            else:
                # If no exact year match, take the first result (usually most relevant)
                best = candidates[0]
                print(f"\n✓ Seleccionado primer resultado (no hay coincidencia exacta de año): {best['imdb_id']}")
            
            result['imdb_id'] = best['imdb_id']
            result['url'] = best['url']
            
            print(f"  IMDb ID: {result['imdb_id']}")
            print(f"  URL: {result['url']}")
        else:
            print(f"\n✗ No se encontraron resultados")
        
    except Exception as e:
        print(f"✗ Error: {e}")
        import traceback
        traceback.print_exc()
    
    finally:
        driver.quit()
    
    return result


def find_multiple_movies(movies_list, headless=False):
    """
    Busca IDs para múltiples películas.
    
    Args:
        movies_list (list): Lista de dicts con 'title' y 'year'
        headless (bool): Si True, ejecuta en modo headless
    
    Returns:
        list: Lista de dicts con información de cada película
    """
    results = []
    
    print("\n" + "="*70)
    print("BÚSQUEDA DE IDs DE IMDb")
    print("="*70)
    
    for idx, movie in enumerate(movies_list, 1):
        print(f"\n[{idx}/{len(movies_list)}]")
        result = find_movie_id(movie['title'], movie['year'], headless=headless)
        results.append(result)
        
        # Be polite with IMDb servers
        if idx < len(movies_list):
            time.sleep(2)
    
    return results


def save_results_json(results, output_file='movie_ids.json'):
    """Save results to JSON file"""
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"\n✓ Resultados guardados en: {output_file}")


def main():
    """Test the movie ID finder with the hype bias movies"""
    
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
    
    # Find IDs for all movies
    results = find_multiple_movies(hype_movies, headless=False)
    
    # Save to JSON
    save_results_json(results, 'PR2/movie_ids.json')
    
    # Print summary
    print("\n" + "="*70)
    print("RESUMEN")
    print("="*70)
    
    found = sum(1 for r in results if r['imdb_id'])
    print(f"\nPelículas encontradas: {found}/{len(results)}")
    
    for r in results:
        status = "✓" if r['imdb_id'] else "✗"
        print(f"\n{status} {r['title']} ({r['year']})")
        if r['imdb_id']:
            print(f"   ID: {r['imdb_id']}")
            print(f"   URL: {r['url']}")


if __name__ == '__main__':
    main()
