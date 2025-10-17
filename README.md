# PR2 - IMDb Review Scraper for Hype Bias Study

Este proyecto extrae reseñas de IMDb para estudiar el "Hype Bias" (sesgo de expectativas) en 10 películas seleccionadas del período 2015-2024.

## Estructura del Proyecto

```
PR2/
├── movie_id_finder.py      # Módulo para buscar IDs de IMDb
├── integrated_scraper.py   # Scraper principal que integra todo
├── README.md              # Este archivo
└── data/                  # Datos generados
    ├── movie_ids/         # JSONs con IDs de películas
    ├── reviews/           # CSVs con reseñas por película
    └── scraping_summary_*.json  # Resumen de cada ejecución
```

## Películas del Estudio

10 películas ideales para estudiar el "Hype Bias":

| # | Película | Año | Razón de elección | Patrón esperado |
|---|----------|-----|-------------------|-----------------|
| 1 | Oppenheimer | 2023 | Boom mediático de Nolan + premiada | Inicialmente sobrevalorada |
| 2 | Barbie | 2023 | Fiebre cultural y marketing extremo | Polarización inicial |
| 3 | Avengers: Endgame | 2019 | Clímax del MCU | Altas reseñas tempranas |
| 4 | The Batman | 2022 | Anticipación tras años de teasers | Mejora o estabilización |
| 5 | Dune: Part One | 2021 | Adaptación esperada + críticas mixas | Aumento tras segunda parte |
| 6 | Star Wars: The Last Jedi | 2017 | Muy divisiva desde el estreno | Caída rápida post-hype |
| 7 | Joker | 2019 | Ganadora en festivales + expectativa | Oscilación de opiniones |
| 8 | Spider-Man: No Way Home | 2021 | Fandom extremo y nostalgia | Reseñas infladas iniciales |
| 9 | Black Panther | 2018 | Alta carga cultural + premios | Posible estabilización |
| 10 | Tenet | 2020 | Confusión inicial por pandemia | Mejora con tiempo |

## Uso

### 1. Solo buscar IDs de películas

```bash
cd PR2
python movie_id_finder.py
```

Esto genera un archivo `PR2/movie_ids.json` con la estructura:

```json
{
  "title": "Oppenheimer",
  "year": 2023,
  "imdb_id": "tt15398776",
  "url": "https://www.imdb.com/title/tt15398776/"
}
```

### 2. Búsqueda de IDs + Scraping completo

```bash
cd PR2
python integrated_scraper.py
```

Este proceso:
1. **Busca automáticamente los IDs de IMDb** para las 10 películas
2. **Guarda los IDs** en `data/movie_ids/movie_ids_TIMESTAMP.json`
3. **Scrapea las reseñas** de cada película
4. **Guarda reseñas individuales** en `data/reviews/MOVIE_YEAR.csv`
5. **Combina todas las reseñas** en `data/reviews/all_reviews_TIMESTAMP.csv`
6. **Genera un resumen** en `data/scraping_summary_TIMESTAMP.json`

## Formato de Datos

### movie_ids.json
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

### reviews CSV
Columnas:
- `User_name`: Nombre del usuario
- `Review_title`: Título de la reseña
- `Review_rating`: Rating (1-10)
- `Review_date`: Fecha de publicación
- `Review_body`: Texto completo de la reseña
- `Movie_name`: Nombre de la película
- `Movie_year`: Año de estreno
- `imdb_id`: ID de IMDb

### scraping_summary.json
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

## Características

### movie_id_finder.py

- ✅ Búsqueda automática en IMDb usando Selenium
- ✅ Extracción del ID (formato tt#######) y URL oficial
- ✅ Selección inteligente basada en:
  - Coincidencia exacta de año
  - Número de votos (relevancia)
  - Posición en resultados
- ✅ Manejo de múltiples coincidencias
- ✅ Salida en formato JSON

### integrated_scraper.py

- ✅ Integración completa con `movie_id_finder`
- ✅ Sin IDs hardcodeados - todo dinámico
- ✅ Busca automáticamente el botón "See more" con múltiples selectores:
  - `ipc-see-more__text` (selector moderno)
  - `ipc-see-more` y `chained-see-more-button`
  - Fallbacks para selectores legacy
- ✅ Scroll automático para cargar todas las reseñas
- ✅ Extracción robusta con múltiples selectores CSS
- ✅ Anti-detección (User-Agent, CDP commands)
- ✅ Manejo de errores y reintentos
- ✅ Archivos separados por película + archivo combinado
- ✅ Resumen detallado del scraping

## Configuración

### Requisitos

```bash
pip install selenium pandas webdriver-manager
```

### Opciones

Ambos scripts aceptan el parámetro `headless`:
- `headless=False` (default): Muestra el navegador (más confiable)
- `headless=True`: Modo invisible (más rápido pero puede ser detectado)

## Arquitectura Limpia

### Separación de Responsabilidades

1. **movie_id_finder.py**: Solo se encarga de buscar IDs
   - Búsqueda en IMDb
   - Extracción de IDs
   - Guardado de resultados

2. **integrated_scraper.py**: Orquesta todo el proceso
   - Importa y usa `movie_id_finder`
   - Scrapea reseñas
   - Genera reportes

### Ventajas

- ✅ Código modular y reutilizable
- ✅ Fácil de mantener y extender
- ✅ Cada módulo puede ejecutarse independientemente
- ✅ Testing más sencillo

## Notas Importantes

1. **Rate Limiting**: El script incluye delays entre requests para ser respetuoso con los servidores de IMDb

2. **Anti-detección**: Usa técnicas para evitar ser bloqueado:
   - User-Agent realista
   - CDP commands para ocultar automatización
   - Delays aleatorios

3. **Robustez**: Múltiples selectores CSS/XPath como fallback para adaptarse a cambios en la estructura de IMDb

4. **Timestamps**: Todos los archivos generados incluyen timestamp para no sobrescribir datos previos

## Troubleshooting

### Error 403 (Forbidden)
- Ejecutar con `headless=False`
- Aumentar delays entre requests
- Verificar User-Agent

### No se encuentran reseñas
- Verificar que el botón "See more" se esté haciendo clic
- Revisar selectores CSS en el código
- Aumentar tiempo de espera después del click

### ID no encontrado
- Verificar título y año exactos
- Buscar manualmente en IMDb para confirmar
- Ajustar lógica de selección en `movie_id_finder.py`

## Autor

Proyecto para estudio de "Hype Bias" en reseñas de películas.
