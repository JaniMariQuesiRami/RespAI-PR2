# Quick Start Guide - PR2

## Setup Rápido (5 minutos)

### 1. Instalar Dependencias
```bash
cd PR2
pip install -r requirements.txt
```

### 2. Opciones de Ejecución

#### Opción A: Solo Buscar IDs (Recomendado para empezar)
```bash
python movie_id_finder.py
```
**Resultado**: `movie_ids.json` con los IDs de las 10 películas

**Tiempo estimado**: 2-3 minutos

---

#### Opción B: Test Rápido con 1 Película
```bash
python test_id_finder.py
```
**Resultado**: Imprime el ID de Oppenheimer

**Tiempo estimado**: 30 segundos

---

#### Opción C: Pipeline Completo (Búsqueda + Scraping)
```bash
python integrated_scraper.py
```
**Resultado**: 
- `data/movie_ids/movie_ids_TIMESTAMP.json`
- `data/reviews/PELICULA_AÑO.csv` (uno por película)
- `data/reviews/all_reviews_TIMESTAMP.csv` (todas combinadas)
- `data/scraping_summary_TIMESTAMP.json`

**Tiempo estimado**: 30-45 minutos (depende de cuántas reseñas encuentre)

---

## Ejemplo de Uso Completo

```bash
# 1. Navegar al directorio
cd /Users/andres/Desktop/RAI/PR2

# 2. Instalar dependencias (solo primera vez)
pip install -r requirements.txt

# 3. Ejecutar scraper completo
python integrated_scraper.py
```

## Ver Resultados

### IDs de Películas
```bash
cat data/movie_ids/movie_ids_*.json | jq
```

### Resumen del Scraping
```bash
cat data/scraping_summary_*.json | jq
```

### Reseñas de una Película
```bash
head -n 20 data/reviews/Oppenheimer_2023.csv
```

### Contar Total de Reseñas
```bash
wc -l data/reviews/all_reviews_*.csv
```

## Verificar Estado

### Ver estructura de archivos generados
```bash
tree data/
```

### Ver últimos logs
Los prints en consola muestran:
- ✓ para éxito
- ✗ para error
- ⚠ para warnings

## Troubleshooting Rápido

### Problema: Error 403
**Solución**: Los scripts ya corren con `headless=False` por defecto (más confiable)

### Problema: No encuentra botón "See More"
**Solución**: El script ya tiene múltiples selectores como fallback y continuará con las reseñas visibles

### Problema: Chromedriver no funciona
**Solución**: 
```bash
pip install --upgrade webdriver-manager
```

### Problema: Muy lento
**Solución**: Reducir el número de películas en `integrated_scraper.py` (líneas 316-327)

## Análisis Rápido con Python

```python
import pandas as pd

# Cargar todas las reseñas
df = pd.read_csv('data/reviews/all_reviews_*.csv')

# Ver estadísticas
print(f"Total reseñas: {len(df)}")
print(f"Películas: {df['Movie_name'].nunique()}")
print(f"\nReseñas por película:")
print(df.groupby('Movie_name').size())

# Ver distribución de ratings
print(f"\nDistribución de ratings:")
print(df['Review_rating'].value_counts())
```

## Estructura de Datos Generada

```
PR2/
└── data/
    ├── movie_ids/
    │   └── movie_ids_20231017_112000.json      # IDs encontrados
    ├── reviews/
    │   ├── Oppenheimer_2023.csv                # Reseñas individuales
    │   ├── Barbie_2023.csv
    │   ├── Avengers_Endgame_2019.csv
    │   ├── ...
    │   └── all_reviews_20231017_112000.csv     # Todas combinadas
    └── scraping_summary_20231017_112000.json   # Resumen del proceso
```

## Próximo Paso: Análisis

Una vez que tengas los datos, puedes:

1. **Análisis Temporal**: Ver cómo cambian los ratings con el tiempo
2. **Word Clouds**: Visualizar palabras más frecuentes
3. **Sentiment Analysis**: Detectar sentimiento positivo/negativo
4. **Comparación**: Comparar patrones entre películas

Ver `ARQUITECTURA.md` para más detalles sobre análisis sugeridos.

## Comandos Útiles

```bash
# Ver progreso en tiempo real (en otra terminal)
tail -f /tmp/scraping_log.txt  # si habilitas logging

# Contar archivos generados
find data/ -type f | wc -l

# Ver tamaño de datos recolectados
du -sh data/

# Buscar películas con más reseñas
for f in data/reviews/*_*.csv; do 
  echo "$(wc -l < "$f") - $(basename "$f")"
done | sort -rn
```

## ¿Necesitas Ayuda?

1. Revisa `README.md` - Documentación completa
2. Revisa `ARQUITECTURA.md` - Detalles técnicos
3. Revisa los prints en consola - Muy informativos
4. Modifica los scripts según necesites - Están bien comentados

---

**¡Listo para empezar!** 🚀

Ejecuta: `python integrated_scraper.py`
