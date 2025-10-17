# Arquitectura del Sistema - PR2

## Resumen Ejecutivo

Sistema modular para scraping de reseñas de IMDb enfocado en el estudio del "Hype Bias". El sistema consta de dos módulos principales que trabajan de forma independiente pero integrada.

## Diagrama de Flujo

```
┌─────────────────────────────────────────────────────────────┐
│                    integrated_scraper.py                     │
│                     (Orquestador Principal)                  │
└─────────────────────────────────────────────────────────────┘
                              │
                              ├─── Paso 1: Búsqueda de IDs
                              │
                    ┌─────────▼──────────┐
                    │ movie_id_finder.py │
                    │                    │
                    │ - find_movie_id()  │
                    │ - find_multiple()  │
                    └─────────┬──────────┘
                              │
                              ▼
                    ┌──────────────────┐
                    │ movie_ids.json   │
                    │ {                │
                    │   title,         │
                    │   year,          │
                    │   imdb_id,       │
                    │   url            │
                    │ }                │
                    └─────────┬────────┘
                              │
                    ┌─────────▼─────────────┐
                    │  Paso 2: Scraping     │
                    │                       │
                    │  scrape_movie_reviews()│
                    └─────────┬─────────────┘
                              │
                              ▼
              ┌───────────────────────────────┐
              │      Archivos de Salida       │
              │                               │
              │  • reviews/Movie_2023.csv    │
              │  • all_reviews_TIMESTAMP.csv │
              │  • scraping_summary.json     │
              └───────────────────────────────┘
```

## Módulos

### 1. movie_id_finder.py

**Propósito**: Búsqueda automática de IDs de IMDb

**Funciones Principales**:

```python
find_movie_id(title, year, headless=False)
    """Busca el ID de IMDb para una película"""
    Input:  title (str), year (int)
    Output: dict con {title, year, imdb_id, url}

find_multiple_movies(movies_list, headless=False)
    """Busca IDs para múltiples películas"""
    Input:  list de dicts con {title, year}
    Output: list de dicts con info completa

save_results_json(results, output_file)
    """Guarda resultados en JSON"""
```

**Lógica de Búsqueda**:

1. Construye URL de búsqueda: `https://www.imdb.com/find/?q={title}+{year}&s=tt`
2. Extrae candidatos de los resultados
3. Filtra por año si es posible
4. Selecciona el de mayor número de votos
5. Extrae IMDb ID (formato tt#######) y URL limpia

**Criterios de Selección**:
- ✅ Coincidencia exacta de año → Prioridad máxima
- ✅ Mayor número de votos → Mayor relevancia
- ✅ Primer resultado → Más relevante según IMDb

### 2. integrated_scraper.py

**Propósito**: Orquestación completa del proceso de scraping

**Funciones Principales**:

```python
scrape_movie_reviews(movie_info, max_reviews=500, headless=False)
    """Scrapea reseñas de una película"""
    Input:  dict con {title, year, imdb_id, url}
    Output: DataFrame con reseñas

setup_driver(headless=False)
    """Configura Selenium con anti-detección"""
    Output: WebDriver configurado

main()
    """Ejecuta el pipeline completo"""
    1. Busca IDs con movie_id_finder
    2. Scrapea reseñas de cada película
    3. Guarda archivos individuales y combinados
    4. Genera resumen
```

**Selectores del Botón "See More"** (en orden de prioridad):

```python
selectors = [
    # Modernos (2024+)
    "//*[contains(@class, 'ipc-see-more__text')]/ancestor::button",
    "//*[contains(@class, 'ipc-see-more__text')]/parent::*",
    "//button[contains(@class, 'ipc-see-more') and contains(@class, 'chained-see-more-button')]",
    
    # Legacy
    "//a[contains(text(), 'See all')]",
    "//button[contains(text(), 'See all')]",
    # ... más fallbacks
]
```

**Selectores de Extracción de Reseñas**:

Cada campo intenta múltiples selectores CSS:

```python
# Título
["h3", "a.title", "[data-testid='review-title']", ...]

# Rating
["[class*='rating']", "[data-testid='review-rating']", ...]

# Contenido
["div.content", "[data-testid='review-overflow']", ...]

# Fecha
[".review-date", "[data-testid='review-date']", "time", ...]

# Usuario
[".display-name-link", "[data-testid='author-link']", ...]
```

### 3. Archivos de Utilidad

**test_id_finder.py**: Testing rápido del buscador de IDs

**requirements.txt**: Dependencias del proyecto

## Flujo de Datos

### Entrada
```python
movies_list = [
    {"title": "Oppenheimer", "year": 2023},
    {"title": "Barbie", "year": 2023},
    ...
]
```

### Paso 1: IDs
```json
[
  {
    "title": "Oppenheimer",
    "year": 2023,
    "imdb_id": "tt15398776",
    "url": "https://www.imdb.com/title/tt15398776/"
  }
]
```

### Paso 2: Reseñas
```csv
User_name,Review_title,Review_rating,Review_date,Review_body,Movie_name,Movie_year,imdb_id
JohnDoe,Amazing film!,10,2023-07-21,This movie was incredible...,Oppenheimer,2023,tt15398776
```

### Salida: Resumen
```json
[
  {
    "movie": "Oppenheimer",
    "year": 2023,
    "imdb_id": "tt15398776",
    "reviews": 487,
    "file": "PR2/data/reviews/Oppenheimer_2023.csv",
    "status": "Exitoso"
  }
]
```

## Estrategias Anti-Detección

### 1. User-Agent Realista
```python
'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
```

### 2. CDP Commands
```python
driver.execute_cdp_cmd('Network.setUserAgentOverride', {...})
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
```

### 3. Opciones de Chrome
```python
--disable-blink-features=AutomationControlled
excludeSwitches=["enable-automation"]
useAutomationExtension=False
```

### 4. Rate Limiting
- Delays de 2-5 segundos entre requests
- Scroll progresivo (no instantáneo)
- Tiempo de espera después de clicks

## Manejo de Errores

### Errores Comunes

1. **Error 403 (Forbidden)**
   - Detección: Check de título de página
   - Solución: Modo no-headless, aumentar delays

2. **Botón "See More" no encontrado**
   - Detección: Timeout en todos los selectores
   - Solución: Continuar con reseñas visibles

3. **ID no encontrado**
   - Detección: imdb_id vacío
   - Solución: Saltar película, reportar en resumen

4. **Timeout en carga de página**
   - Detección: TimeoutException
   - Solución: Reintentar con más tiempo

## Escalabilidad

### Configuración Actual
- 10 películas
- ~500 reseñas por película
- ~5,000 reseñas totales

### Para Escalar
1. **Más películas**: Simplemente agregar al array `hype_movies`
2. **Más reseñas**: Aumentar `max_reviews` y `max_scrolls`
3. **Paralelización**: Posible con multiprocessing (cuidado con rate limiting)
4. **Base de datos**: Cambiar CSV por SQLite/PostgreSQL

## Ventajas de la Arquitectura

### ✅ Modularidad
- Cada módulo es independiente
- Fácil de testear por separado
- Reutilizable en otros proyectos

### ✅ Mantenibilidad
- Código limpio y documentado
- Separación de responsabilidades
- Fácil de debuggear

### ✅ Flexibilidad
- Múltiples selectores (adaptable a cambios de IMDb)
- Configuración por parámetros
- Extensible a nuevas features

### ✅ Trazabilidad
- Timestamps en archivos
- Resúmenes JSON detallados
- No sobrescribe datos previos

## Uso Recomendado

### Desarrollo/Testing
```bash
# Test rápido del ID finder
python test_id_finder.py

# Solo buscar IDs
python movie_id_finder.py
```

### Producción
```bash
# Pipeline completo
python integrated_scraper.py
```

### Análisis Posterior
Los archivos CSV pueden importarse directamente a:
- Pandas (análisis en Python)
- Excel/Google Sheets (análisis manual)
- R (análisis estadístico)
- Jupyter Notebooks (exploratorio)

## Próximos Pasos Sugeridos

1. **Análisis Temporal**: Agrupar reseñas por períodos (0-7 días, 8-30, 31-90, 90+)
2. **Sentiment Analysis**: Aplicar NLP para detectar sentimiento
3. **Rating vs Time**: Correlación entre rating y tiempo desde estreno
4. **Visualizaciones**: Gráficos de evolución del hype
5. **Estadísticas**: Media, mediana, desviación estándar por período

## Conclusión

Sistema robusto, modular y escalable para el estudio del Hype Bias en películas. La arquitectura permite:
- Ejecución independiente de cada paso
- Fácil debugging y mantenimiento
- Adaptación a cambios en IMDb
- Extensión a nuevas funcionalidades
