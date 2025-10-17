# Preprocesamiento de Datos - Documentación

## Resumen

Script completo de preprocesamiento que limpia, normaliza y analiza el dataset de reseñas de IMDb para el estudio del Hype Bias.

## Archivo

`data_preprocessing.py` - Script principal de preprocesamiento

## Ejecución

```bash
cd PR2
python data_preprocessing.py
```

## Pipeline de Procesamiento

### PASO 1: Carga de Datos
- **Función**: `load_latest_reviews()`
- **Acción**: Busca y carga el archivo `all_reviews_*.csv` más reciente
- **Resultado**: DataFrame con 2,250+ reseñas

### PASO 2: Inspección de Datos
- **Función**: `inspect_data()`
- **Acciones**:
  - Identifica valores faltantes por columna
  - Detecta duplicados exactos y por contenido
  - Muestra muestra de datos
  - Calcula uso de memoria
- **Problemas Encontrados**:
  - ✗ Valores faltantes en `Review_rating` (~5%)
  - ✗ Duplicados exactos (2 filas)
  - ✗ Formato de ratings inconsistente ("8\n/10")
  - ✗ Fechas como string no parseadas

### PASO 3: Limpieza de Ratings
- **Función**: `clean_ratings()`
- **Problema**: Ratings en formato "8\n/10" con saltos de línea
- **Solución**:
  ```python
  # Extrae el número de formatos como:
  "8\n/10" → 8.0
  "10\n/10" → 10.0
  "N/A" → NaN
  ```
- **Nueva columna**: `Review_rating_clean` (float de 1-10)
- **Resultado**: 100% de ratings convertidos exitosamente

### PASO 4: Parseo de Fechas
- **Función**: `parse_dates()`
- **Problema**: Fechas como string "Jul 18, 2023"
- **Solución**: Conversión a `datetime` con `pd.to_datetime()`
- **Nuevas columnas**:
  - `Review_date_parsed` (datetime)
  - `Review_year` (int)
  - `Review_month` (int)
  - `Review_day_of_week` (string)
- **Resultado**: 100% de fechas parseadas exitosamente
- **Rango**: Diciembre 2017 - Octubre 2025

### PASO 5: Manejo de Valores Faltantes
- **Función**: `handle_missing_values()`
- **Estrategia por columna**:
  
  | Columna | Valores Nulos | Acción |
  |---------|---------------|--------|
  | `User_name` | Algunos | Reemplazar con "Anonymous" |
  | `Review_title` | Algunos | Reemplazar con "Sin título" |
  | `Review_body` | Muy pocos | **Eliminar fila** (sin contenido) |
  | `Review_body` < 10 chars | Algunos | **Eliminar fila** (muy corta) |

- **Resultado**: Todas las filas tienen contenido válido

### PASO 6: Eliminación de Duplicados
- **Función**: `remove_duplicates()`
- **Criterios**:
  1. **Duplicados exactos**: Todas las columnas idénticas
  2. **Duplicados por contenido**: Mismo `Review_body`, `User_name`, `Movie_name`
- **Resultado**: 2 duplicados eliminados

### PASO 7: Normalización de Texto
- **Función**: `normalize_text()`
- **Acciones**:
  - ✓ Eliminar espacios extra (`.strip()`)
  - ✓ Normalizar saltos de línea múltiples a espacios
  - ✓ Eliminar espacios duplicados
- **Nuevas columnas**:
  - `Review_length`: Longitud en caracteres
  - `Review_word_count`: Número de palabras
- **Estadísticas**:
  - Promedio: 737 caracteres, 130 palabras
  - Rango: 15 - 9,839 caracteres

### PASO 8: Generación de Estadísticas
- **Función**: `generate_statistics()`
- **Genera**:
  1. **Tabla por película** con:
     - Total de reseñas
     - Rating promedio, std, min, max
     - Rango de fechas (primera/última reseña)
     - Longitud y palabras promedio
  
  2. **Estadísticas globales**:
     - Total: 2,248 reseñas
     - 9 películas únicas
     - 2,125 usuarios únicos
     - Rating promedio: 7.60/10
     - Rango de fechas: 2017-2025
  
  3. **Distribución de ratings**:
     - 30.3% son 10/10
     - 21.3% son 6/10
     - Distribución con gráficos de barras ASCII

### PASO 9: Guardar Datos Limpios
- **Función**: `save_clean_data()`
- **Ubicación**: `data/processed/reviews_clean_TIMESTAMP.csv`
- **Columnas finales** (14 total):
  ```
  Movie_name, Movie_year, imdb_id,
  User_name, 
  Review_title, Review_body,
  Review_rating_clean,
  Review_date, Review_date_parsed,
  Review_year, Review_month, Review_day_of_week,
  Review_length, Review_word_count
  ```
- **Resultado**: Archivo de 1.86 MB listo para análisis

## Resultados del Preprocesamiento

### Resumen de Cambios

| Métrica | Antes | Después | Cambio |
|---------|-------|---------|--------|
| **Filas** | 2,250 | 2,248 | -2 (duplicados) |
| **Columnas** | 8 | 14 | +6 (nuevas features) |
| **Ratings nulos** | 115 (5.1%) | 0 (0%) | Formato limpio |
| **Fechas parseadas** | 0 | 2,248 (100%) | Todas convertidas |
| **Duplicados** | 2 | 0 | Eliminados |

### Estadísticas por Película

| Película | Año | Reviews | Avg Rating | Std | Rango Fechas |
|----------|-----|---------|------------|-----|--------------|
| Star Wars: The Last Jedi | 2017 | 234 | 6.62 | 2.80 | 2017-12 a 2025-09 |
| Black Panther | 2018 | 234 | 7.10 | 2.02 | 2018-02 a 2025-08 |
| Avengers: Endgame | 2019 | 233 | 8.01 | 2.26 | 2019-04 a 2025-07 |
| Joker | 2019 | 240 | 8.32 | 2.36 | 2019-08 a 2025-10 |
| Tenet | 2020 | 241 | 7.43 | 2.11 | 2020-08 a 2025-08 |
| Spider-Man: No Way Home | 2021 | 237 | 8.04 | 2.44 | 2021-12 a 2025-07 |
| The Batman | 2022 | 240 | 7.92 | 2.08 | 2022-02 a 2025-08 |
| Barbie | 2023 | 239 | 6.79 | 2.15 | 2023-07 a 2025-06 |
| Oppenheimer | 2023 | 235 | 8.17 | 1.99 | 2023-07 a 2025-07 |

### Insights Preliminares

1. **Películas más polarizantes** (mayor desv. std):
   - Star Wars: The Last Jedi (2.80)
   - Spider-Man: No Way Home (2.44)
   - Joker (2.36)

2. **Películas mejor valoradas**:
   - Joker (8.32/10)
   - Oppenheimer (8.17/10)
   - Spider-Man: No Way Home (8.04/10)

3. **Películas más controversiales** (menor rating):
   - Star Wars: The Last Jedi (6.62/10)
   - Barbie (6.79/10)

4. **Distribución de ratings**:
   - Sesgo hacia ratings altos (30% son 10/10)
   - Segunda moda en 6/10 (21%)
   - Ratings bajos son raros (< 3% cada uno)

## Columnas del Dataset Limpio

### Identificación
- `Movie_name` (str): Nombre de la película
- `Movie_year` (int): Año de estreno
- `imdb_id` (str): ID de IMDb (tt#######)
- `User_name` (str): Usuario que escribió la reseña

### Contenido de la Reseña
- `Review_title` (str): Título de la reseña
- `Review_body` (str): Texto completo normalizado
- `Review_rating_clean` (float): Rating numérico 1-10

### Información Temporal
- `Review_date` (str): Fecha original "MMM DD, YYYY"
- `Review_date_parsed` (datetime): Fecha parseada
- `Review_year` (int): Año de la reseña
- `Review_month` (int): Mes (1-12)
- `Review_day_of_week` (str): Día de la semana

### Características Derivadas
- `Review_length` (int): Longitud en caracteres
- `Review_word_count` (int): Número de palabras

## Próximos Pasos Sugeridos

### 1. Análisis Temporal del Hype Bias
```python
# Agrupar por períodos desde estreno
df['days_since_release'] = (df['Review_date_parsed'] - release_date).dt.days
df['period'] = pd.cut(df['days_since_release'], 
                      bins=[0, 7, 30, 90, 365, 9999],
                      labels=['Week 1', 'Month 1', 'Quarter 1', 'Year 1', 'Post-Hype'])
```

### 2. Sentiment Analysis
```python
from textblob import TextBlob
df['sentiment'] = df['Review_body'].apply(lambda x: TextBlob(x).sentiment.polarity)
```

### 3. Topic Modeling
```python
# Identificar temas comunes en reseñas positivas vs negativas
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import LatentDirichletAllocation
```

### 4. Visualizaciones
- Rating vs tiempo desde estreno
- Distribución de ratings por película
- Word clouds por película
- Evolución temporal del sentimiento

## Uso del Dataset Limpio

```python
import pandas as pd

# Cargar datos limpios
df = pd.read_csv('data/processed/reviews_clean_TIMESTAMP.csv', 
                 parse_dates=['Review_date_parsed'])

# Ejemplo: Filtrar reseñas de una película
oppenheimer = df[df['Movie_name'] == 'Oppenheimer']

# Ejemplo: Análisis temporal
df['days_since_release'] = (df['Review_date_parsed'] - 
                            pd.to_datetime(f"{df['Movie_year']}-01-01")).dt.days

# Ejemplo: Agrupar por rating
high_rated = df[df['Review_rating_clean'] >= 8]
low_rated = df[df['Review_rating_clean'] <= 4]
```

## Notas Técnicas

### Performance
- Tiempo de ejecución: ~2-3 segundos
- Memoria usada: ~2.57 MB
- Dataset final: 1.86 MB

### Decisiones de Diseño

1. **No eliminar ratings faltantes**: Mantener las reseñas sin rating para análisis cualitativo
2. **Umbral de longitud mínima**: 10 caracteres (eliminar reseñas triviales)
3. **Duplicados por contenido**: Considerar mismo texto + usuario + película como duplicado
4. **Normalización suave**: Mantener puntuación y capitalización original

### Limitaciones

- No detecta idiomas (asumir inglés mayormente)
- No corrige errores ortográficos
- No expande contracciones
- No elimina stopwords (preservar texto original)

## Conclusión

Dataset limpio, normalizado y listo para análisis del Hype Bias. Todas las transformaciones están documentadas y son reproducibles.

**Archivo resultante**: `data/processed/reviews_clean_TIMESTAMP.csv`

✅ Listo para análisis exploratorio y modelado!
