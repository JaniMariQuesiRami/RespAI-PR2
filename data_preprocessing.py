"""
Preprocesamiento de Reseñas de IMDb
====================================
Este script limpia, normaliza y analiza el dataset de reseñas extraídas de IMDb.

Pasos de limpieza:
1. Cargar datos
2. Inspeccionar estructura y problemas
3. Limpiar ratings (extraer número de texto como "8/10")
4. Parsear fechas a formato datetime
5. Manejar valores faltantes
6. Eliminar duplicados
7. Normalizar texto
8. Generar estadísticas descriptivas
9. Guardar dataset limpio
10. Generar visualizaciones (gráficos y tablas en PNG)
"""

import pandas as pd
import numpy as np
import re
from datetime import datetime
import os
from pathlib import Path
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.table import Table
import seaborn as sns

# Configurar estilo de gráficos
plt.style.use('seaborn-v0_8-darkgrid')
sns.set_palette("husl")


def load_latest_reviews(data_folder='data/reviews'):
    """
    Carga el archivo de reseñas más reciente (con timestamp más reciente)
    """
    print("="*70)
    print("PASO 1: CARGA DE DATOS")
    print("="*70)
    
    review_files = list(Path(data_folder).glob('all_reviews_*.csv'))
    
    if not review_files:
        raise FileNotFoundError(f"No se encontraron archivos de reseñas en {data_folder}")
    
    # Encontrar el archivo más reciente
    latest_file = max(review_files, key=lambda x: x.stat().st_mtime)
    
    print(f"\n✓ Cargando archivo: {latest_file.name}")
    df = pd.read_csv(latest_file)
    
    print(f"  • Filas cargadas: {len(df):,}")
    print(f"  • Columnas: {len(df.columns)}")
    print(f"  • Columnas disponibles: {', '.join(df.columns)}")
    
    return df, latest_file


def inspect_data(df):
    """
    Inspecciona el dataset para identificar problemas
    """
    print("\n" + "="*70)
    print("PASO 2: INSPECCIÓN DE DATOS")
    print("="*70)
    
    # Información general
    print("\n📊 Información General:")
    print(f"  • Total de reseñas: {len(df):,}")
    print(f"  • Memoria usada: {df.memory_usage(deep=True).sum() / 1024**2:.2f} MB")
    
    # Valores faltantes
    print("\n🔍 Valores Faltantes:")
    missing = df.isnull().sum()
    missing_pct = (missing / len(df) * 100).round(2)
    
    for col in df.columns:
        if missing[col] > 0:
            print(f"  • {col}: {missing[col]:,} ({missing_pct[col]}%)")
    
    if missing.sum() == 0:
        print("  ✓ No hay valores faltantes")
    
    # Duplicados
    print("\n🔄 Duplicados:")
    duplicates = df.duplicated().sum()
    print(f"  • Filas duplicadas: {duplicates:,}")
    
    # Duplicados por contenido de reseña
    dup_by_content = df.duplicated(subset=['Review_body', 'User_name', 'Movie_name']).sum()
    print(f"  • Duplicados por contenido: {dup_by_content:,}")
    
    # Muestra de datos
    print("\n📝 Muestra de datos (primeras 3 filas):")
    print(df.head(3).to_string())
    
    return {
        'missing': missing.to_dict(),
        'duplicates': duplicates,
        'dup_by_content': dup_by_content
    }


def clean_ratings(df):
    """
    Limpia la columna de ratings para extraer valores numéricos
    
    Ejemplos de valores encontrados:
    - "8\n/10" → 8.0
    - "10\n/10" → 10.0
    - "N/A" → NaN
    - "" → NaN
    """
    print("\n" + "="*70)
    print("PASO 3: LIMPIEZA DE RATINGS")
    print("="*70)
    
    print("\n📊 Valores únicos de rating (muestra):")
    print(f"  Ejemplos originales: {df['Review_rating'].head(10).tolist()}")
    
    # Función para extraer el número del rating
    def extract_rating(rating_str):
        if pd.isna(rating_str) or rating_str == 'N/A' or rating_str == '':
            return np.nan
        
        # Buscar un número seguido de /10
        match = re.search(r'(\d+)\s*/\s*10', str(rating_str))
        if match:
            return float(match.group(1))
        
        # Si no hay /10, intentar extraer solo el número
        match = re.search(r'(\d+)', str(rating_str))
        if match:
            num = float(match.group(1))
            # Si es mayor a 10, probablemente está mal formateado
            if num <= 10:
                return num
        
        return np.nan
    
    # Aplicar limpieza
    df['Review_rating_clean'] = df['Review_rating'].apply(extract_rating)
    
    # Estadísticas
    original_non_null = df['Review_rating'].notna().sum()
    clean_non_null = df['Review_rating_clean'].notna().sum()
    
    print(f"\n✓ Ratings procesados:")
    print(f"  • Originales no nulos: {original_non_null:,}")
    print(f"  • Limpios no nulos: {clean_non_null:,}")
    print(f"  • Perdidos en limpieza: {original_non_null - clean_non_null:,}")
    print(f"\n  Distribución de ratings:")
    print(f"  • Mínimo: {df['Review_rating_clean'].min()}")
    print(f"  • Máximo: {df['Review_rating_clean'].max()}")
    print(f"  • Media: {df['Review_rating_clean'].mean():.2f}")
    print(f"  • Mediana: {df['Review_rating_clean'].median():.2f}")
    
    return df


def parse_dates(df):
    """
    Parsea la columna de fechas a formato datetime
    
    Ejemplo: "Jul 18, 2023" → datetime
    """
    print("\n" + "="*70)
    print("PASO 4: PARSEO DE FECHAS")
    print("="*70)
    
    print("\n📅 Ejemplos de fechas originales:")
    print(f"  {df['Review_date'].head(5).tolist()}")
    
    # Parsear fechas
    df['Review_date_parsed'] = pd.to_datetime(df['Review_date'], format='%b %d, %Y', errors='coerce')
    
    # Verificar éxito del parseo
    parsed_count = df['Review_date_parsed'].notna().sum()
    total_count = len(df)
    
    print(f"\n✓ Fechas parseadas:")
    print(f"  • Exitosas: {parsed_count:,} ({parsed_count/total_count*100:.1f}%)")
    print(f"  • Fallidas: {total_count - parsed_count:,}")
    
    if parsed_count > 0:
        print(f"\n  Rango de fechas:")
        print(f"  • Más antigua: {df['Review_date_parsed'].min()}")
        print(f"  • Más reciente: {df['Review_date_parsed'].max()}")
        
        # Extraer componentes útiles
        df['Review_year'] = df['Review_date_parsed'].dt.year
        df['Review_month'] = df['Review_date_parsed'].dt.month
        df['Review_day_of_week'] = df['Review_date_parsed'].dt.day_name()
    
    return df


def handle_missing_values(df):
    """
    Maneja valores faltantes según el tipo de columna
    """
    print("\n" + "="*70)
    print("PASO 5: MANEJO DE VALORES FALTANTES")
    print("="*70)
    
    initial_rows = len(df)
    
    # User_name: Reemplazar con "Anonymous"
    if df['User_name'].isnull().any():
        null_count = df['User_name'].isnull().sum()
        df['User_name'].fillna('Anonymous', inplace=True)
        print(f"\n  • User_name: {null_count:,} nulos → 'Anonymous'")
    
    # Review_title: Reemplazar con "Sin título"
    if df['Review_title'].isnull().any():
        null_count = df['Review_title'].isnull().sum()
        df['Review_title'].fillna('Sin título', inplace=True)
        print(f"  • Review_title: {null_count:,} nulos → 'Sin título'")
    
    # Review_body: Eliminar filas sin cuerpo (no hay reseña real)
    body_nulls = df['Review_body'].isnull().sum()
    if body_nulls > 0:
        df = df[df['Review_body'].notna()]
        print(f"  • Review_body: {body_nulls:,} filas eliminadas (sin contenido)")
    
    # Review_body vacío o muy corto
    short_reviews = (df['Review_body'].str.len() < 10).sum()
    if short_reviews > 0:
        df = df[df['Review_body'].str.len() >= 10]
        print(f"  • Review_body: {short_reviews:,} filas eliminadas (< 10 caracteres)")
    
    final_rows = len(df)
    print(f"\n✓ Filas después de limpieza: {final_rows:,} (perdidas: {initial_rows - final_rows:,})")
    
    return df


def remove_duplicates(df):
    """
    Elimina reseñas duplicadas basándose en contenido y usuario
    """
    print("\n" + "="*70)
    print("PASO 6: ELIMINACIÓN DE DUPLICADOS")
    print("="*70)
    
    initial_rows = len(df)
    
    # Duplicados exactos (todas las columnas)
    exact_dups = df.duplicated().sum()
    if exact_dups > 0:
        df = df.drop_duplicates()
        print(f"\n  • Duplicados exactos eliminados: {exact_dups:,}")
    
    # Duplicados por contenido (mismo usuario, misma película, mismo texto)
    content_dups = df.duplicated(subset=['Review_body', 'User_name', 'Movie_name']).sum()
    if content_dups > 0:
        df = df.drop_duplicates(subset=['Review_body', 'User_name', 'Movie_name'])
        print(f"  • Duplicados por contenido eliminados: {content_dups:,}")
    
    final_rows = len(df)
    print(f"\n✓ Filas después de eliminar duplicados: {final_rows:,} (perdidas: {initial_rows - final_rows:,})")
    
    return df


def normalize_text(df):
    """
    Normaliza campos de texto para consistencia
    """
    print("\n" + "="*70)
    print("PASO 7: NORMALIZACIÓN DE TEXTO")
    print("="*70)
    
    # Eliminar espacios extra en títulos y nombres
    df['Review_title'] = df['Review_title'].str.strip()
    df['User_name'] = df['User_name'].str.strip()
    df['Movie_name'] = df['Movie_name'].str.strip()
    
    # Limpiar saltos de línea innecesarios en Review_body
    df['Review_body'] = df['Review_body'].str.replace(r'\n+', ' ', regex=True)
    df['Review_body'] = df['Review_body'].str.replace(r'\s+', ' ', regex=True)
    df['Review_body'] = df['Review_body'].str.strip()
    
    # Agregar longitud del cuerpo de la reseña
    df['Review_length'] = df['Review_body'].str.len()
    df['Review_word_count'] = df['Review_body'].str.split().str.len()
    
    print("\n✓ Texto normalizado:")
    print(f"  • Longitud promedio de reseñas: {df['Review_length'].mean():.0f} caracteres")
    print(f"  • Palabras promedio: {df['Review_word_count'].mean():.0f} palabras")
    print(f"  • Reseña más corta: {df['Review_length'].min()} caracteres")
    print(f"  • Reseña más larga: {df['Review_length'].max()} caracteres")
    
    return df


def generate_statistics(df):
    """
    Genera estadísticas descriptivas del dataset limpio
    """
    print("\n" + "="*70)
    print("PASO 8: ESTADÍSTICAS DESCRIPTIVAS")
    print("="*70)
    
    # Estadísticas por película
    print("\n" + "="*70)
    print("📊 ESTADÍSTICAS POR PELÍCULA")
    print("="*70)
    
    movie_stats = df.groupby('Movie_name').agg({
        'Review_rating_clean': ['count', 'mean', 'std', 'min', 'max'],
        'Review_date_parsed': ['min', 'max'],
        'Review_length': 'mean',
        'Review_word_count': 'mean'
    }).round(2)
    
    # Aplanar columnas multinivel
    movie_stats.columns = ['_'.join(col).strip() for col in movie_stats.columns.values]
    movie_stats = movie_stats.rename(columns={
        'Review_rating_clean_count': 'Total_Reviews',
        'Review_rating_clean_mean': 'Avg_Rating',
        'Review_rating_clean_std': 'Std_Rating',
        'Review_rating_clean_min': 'Min_Rating',
        'Review_rating_clean_max': 'Max_Rating',
        'Review_date_parsed_min': 'First_Review',
        'Review_date_parsed_max': 'Last_Review',
        'Review_length_mean': 'Avg_Length',
        'Review_word_count_mean': 'Avg_Words'
    })
    
    # Agregar año de película
    movie_year = df.groupby('Movie_name')['Movie_year'].first()
    movie_stats['Movie_Year'] = movie_year
    
    # Reordenar columnas
    cols_order = ['Movie_Year', 'Total_Reviews', 'Avg_Rating', 'Std_Rating', 
                  'Min_Rating', 'Max_Rating', 'First_Review', 'Last_Review', 
                  'Avg_Length', 'Avg_Words']
    movie_stats = movie_stats[cols_order]
    
    # Ordenar por año de película
    movie_stats = movie_stats.sort_values('Movie_Year')
    
    print("\n" + movie_stats.to_string())
    
    # Estadísticas globales
    print("\n" + "="*70)
    print("📊 ESTADÍSTICAS GLOBALES")
    print("="*70)
    
    print(f"""
Total de Reseñas: {len(df):,}
Películas Únicas: {df['Movie_name'].nunique()}
Usuarios Únicos: {df['User_name'].nunique()}

RATINGS:
  • Promedio General: {df['Review_rating_clean'].mean():.2f}/10
  • Desviación Estándar: {df['Review_rating_clean'].std():.2f}
  • Mediana: {df['Review_rating_clean'].median():.1f}
  • Rango: {df['Review_rating_clean'].min():.0f} - {df['Review_rating_clean'].max():.0f}

FECHAS:
  • Primera Reseña: {df['Review_date_parsed'].min().strftime('%B %d, %Y')}
  • Última Reseña: {df['Review_date_parsed'].max().strftime('%B %d, %Y')}
  • Años Cubiertos: {df['Review_year'].nunique()}
  • Rango de Años: {int(df['Review_year'].min())} - {int(df['Review_year'].max())}

CONTENIDO:
  • Longitud Promedio: {df['Review_length'].mean():.0f} caracteres
  • Palabras Promedio: {df['Review_word_count'].mean():.0f} palabras
  • Reseña más corta: {df['Review_length'].min()} caracteres
  • Reseña más larga: {df['Review_length'].max():,} caracteres
    """)
    
    # Distribución de ratings
    print("\n" + "="*70)
    print("📊 DISTRIBUCIÓN DE RATINGS")
    print("="*70)
    print("\nConteo por rating:")
    rating_dist = df['Review_rating_clean'].value_counts().sort_index()
    for rating, count in rating_dist.items():
        bar = '█' * int(count / len(df) * 50)
        print(f"  {rating:2.0f}/10: {count:4,} {bar} ({count/len(df)*100:.1f}%)")
    
    return movie_stats


def create_visualizations(df, movie_stats):
    """
    Crea visualizaciones y las guarda como PNG
    """
    print("\n" + "="*70)
    print("PASO 8B: GENERACIÓN DE VISUALIZACIONES")
    print("="*70)
    
    # Crear carpeta para visualizaciones
    viz_folder = Path('data/visualizations')
    viz_folder.mkdir(parents=True, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. TABLA DE ESTADÍSTICAS POR PELÍCULA
    print("\n📊 Generando tabla de estadísticas por película...")
    
    fig, ax = plt.subplots(figsize=(16, 10))
    ax.axis('tight')
    ax.axis('off')
    
    # Preparar datos para la tabla
    table_data = movie_stats.copy()
    table_data = table_data.reset_index()
    
    # Formatear fechas
    table_data['First_Review'] = pd.to_datetime(table_data['First_Review']).dt.strftime('%Y-%m-%d')
    table_data['Last_Review'] = pd.to_datetime(table_data['Last_Review']).dt.strftime('%Y-%m-%d')
    
    # Formatear números
    table_data['Total_Reviews'] = table_data['Total_Reviews'].astype(int)
    table_data['Avg_Rating'] = table_data['Avg_Rating'].round(2)
    table_data['Std_Rating'] = table_data['Std_Rating'].round(2)
    table_data['Avg_Length'] = table_data['Avg_Length'].round(0).astype(int)
    table_data['Avg_Words'] = table_data['Avg_Words'].round(0).astype(int)
    
    # Renombrar columnas para la tabla
    table_data.columns = ['Película', 'Año', 'Total Reviews', 'Rating Promedio', 
                          'Desv. Std', 'Rating Mín', 'Rating Máx', 
                          'Primera Review', 'Última Review', 'Long. Prom.', 'Palabras Prom.']
    
    # Crear tabla
    table = ax.table(cellText=table_data.values,
                     colLabels=table_data.columns,
                     cellLoc='center',
                     loc='center',
                     bbox=[0, 0, 1, 1])
    
    table.auto_set_font_size(False)
    table.set_fontsize(9)
    table.scale(1, 2)
    
    # Colorear encabezados
    for i in range(len(table_data.columns)):
        table[(0, i)].set_facecolor('#4CAF50')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # Colorear filas alternadas
    for i in range(1, len(table_data) + 1):
        for j in range(len(table_data.columns)):
            if i % 2 == 0:
                table[(i, j)].set_facecolor('#f0f0f0')
    
    plt.title('Estadísticas por Película - Estudio Hype Bias', 
              fontsize=16, fontweight='bold', pad=20)
    
    table_file = viz_folder / f'movie_statistics_table_{timestamp}.png'
    plt.savefig(table_file, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ Guardada: {table_file.name}")
    
    # 2. GRÁFICO DE RATINGS PROMEDIO POR PELÍCULA
    print("\n📊 Generando gráfico de ratings promedio...")
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    movies = movie_stats.reset_index()
    movies = movies.sort_values('Avg_Rating', ascending=True)
    
    colors = plt.cm.RdYlGn(movies['Avg_Rating'] / 10)
    bars = ax.barh(movies['Movie_name'], movies['Avg_Rating'], color=colors)
    
    # Añadir valores en las barras
    for i, (idx, row) in enumerate(movies.iterrows()):
        ax.text(row['Avg_Rating'] + 0.1, i, f"{row['Avg_Rating']:.2f}", 
                va='center', fontweight='bold', fontsize=10)
    
    ax.set_xlabel('Rating Promedio', fontsize=12, fontweight='bold')
    ax.set_ylabel('Película', fontsize=12, fontweight='bold')
    ax.set_title('Ratings Promedio por Película (1-10)', fontsize=16, fontweight='bold', pad=20)
    ax.set_xlim(0, 10)
    ax.grid(axis='x', alpha=0.3)
    
    # Añadir línea de referencia
    ax.axvline(x=movies['Avg_Rating'].mean(), color='red', linestyle='--', 
               linewidth=2, label=f'Promedio Global: {movies["Avg_Rating"].mean():.2f}')
    ax.legend()
    
    rating_file = viz_folder / f'average_ratings_{timestamp}.png'
    plt.savefig(rating_file, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ Guardada: {rating_file.name}")
    
    # 3. DISTRIBUCIÓN DE RATINGS (HISTOGRAMA)
    print("\n📊 Generando distribución de ratings...")
    
    fig, ax = plt.subplots(figsize=(12, 8))
    
    rating_counts = df['Review_rating_clean'].value_counts().sort_index()
    colors_dist = plt.cm.RdYlGn(rating_counts.index / 10)
    
    bars = ax.bar(rating_counts.index, rating_counts.values, color=colors_dist, 
                  edgecolor='black', linewidth=1.5)
    
    # Añadir valores encima de las barras
    for bar in bars:
        height = bar.get_height()
        ax.text(bar.get_x() + bar.get_width()/2., height,
                f'{int(height)}\n({height/len(df)*100:.1f}%)',
                ha='center', va='bottom', fontweight='bold', fontsize=9)
    
    ax.set_xlabel('Rating', fontsize=12, fontweight='bold')
    ax.set_ylabel('Número de Reseñas', fontsize=12, fontweight='bold')
    ax.set_title('Distribución de Ratings de Todas las Películas', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.set_xticks(range(1, 11))
    ax.grid(axis='y', alpha=0.3)
    
    dist_file = viz_folder / f'rating_distribution_{timestamp}.png'
    plt.savefig(dist_file, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ Guardada: {dist_file.name}")
    
    # 4. NÚMERO DE REVIEWS POR PELÍCULA
    print("\n📊 Generando gráfico de reviews por película...")
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    review_counts = movie_stats.reset_index()
    review_counts = review_counts.sort_values('Total_Reviews', ascending=True)
    
    colors_reviews = plt.cm.viridis(review_counts['Total_Reviews'] / review_counts['Total_Reviews'].max())
    bars = ax.barh(review_counts['Movie_name'], review_counts['Total_Reviews'], color=colors_reviews)
    
    # Añadir valores en las barras
    for i, (idx, row) in enumerate(review_counts.iterrows()):
        ax.text(row['Total_Reviews'] + 2, i, f"{int(row['Total_Reviews'])}", 
                va='center', fontweight='bold', fontsize=10)
    
    ax.set_xlabel('Número de Reseñas', fontsize=12, fontweight='bold')
    ax.set_ylabel('Película', fontsize=12, fontweight='bold')
    ax.set_title('Total de Reseñas por Película', fontsize=16, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    reviews_file = viz_folder / f'reviews_per_movie_{timestamp}.png'
    plt.savefig(reviews_file, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ Guardada: {reviews_file.name}")
    
    # 5. DESVIACIÓN ESTÁNDAR (POLARIZACIÓN)
    print("\n📊 Generando gráfico de polarización...")
    
    fig, ax = plt.subplots(figsize=(14, 8))
    
    polarization = movie_stats.reset_index()
    polarization = polarization.sort_values('Std_Rating', ascending=True)
    
    colors_pol = plt.cm.YlOrRd(polarization['Std_Rating'] / polarization['Std_Rating'].max())
    bars = ax.barh(polarization['Movie_name'], polarization['Std_Rating'], color=colors_pol)
    
    # Añadir valores en las barras
    for i, (idx, row) in enumerate(polarization.iterrows()):
        ax.text(row['Std_Rating'] + 0.05, i, f"{row['Std_Rating']:.2f}", 
                va='center', fontweight='bold', fontsize=10)
    
    ax.set_xlabel('Desviación Estándar', fontsize=12, fontweight='bold')
    ax.set_ylabel('Película', fontsize=12, fontweight='bold')
    ax.set_title('Polarización de Opiniones por Película (Mayor = Más Divisiva)', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.grid(axis='x', alpha=0.3)
    
    # Añadir línea de referencia
    ax.axvline(x=polarization['Std_Rating'].mean(), color='red', linestyle='--', 
               linewidth=2, label=f'Promedio: {polarization["Std_Rating"].mean():.2f}')
    ax.legend()
    
    pol_file = viz_folder / f'polarization_{timestamp}.png'
    plt.savefig(pol_file, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ Guardada: {pol_file.name}")
    
    # 6. ESTADÍSTICAS GLOBALES (INFOGRÁFICO)
    print("\n📊 Generando infográfico de estadísticas globales...")
    
    fig = plt.figure(figsize=(14, 10))
    ax = fig.add_subplot(111)
    ax.axis('off')
    
    # Título principal
    fig.suptitle('Estadísticas Globales - Estudio Hype Bias', 
                 fontsize=20, fontweight='bold', y=0.98)
    
    # Crear cajas con estadísticas
    stats_text = f"""
    
    CONJUNTO DE DATOS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
    📊  Total de Reseñas:  {len(df):,}
    🎬  Películas Únicas:  {df['Movie_name'].nunique()}
    👥  Usuarios Únicos:   {df['User_name'].nunique():,}
    
    
    RATINGS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
    ⭐  Promedio General:       {df['Review_rating_clean'].mean():.2f} / 10
    📈  Desviación Estándar:    {df['Review_rating_clean'].std():.2f}
    📊  Mediana:                {df['Review_rating_clean'].median():.1f} / 10
    📉  Rango:                  {df['Review_rating_clean'].min():.0f} - {df['Review_rating_clean'].max():.0f}
    
    
    FECHAS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
    📅  Primera Reseña:    {df['Review_date_parsed'].min().strftime('%B %d, %Y')}
    📅  Última Reseña:     {df['Review_date_parsed'].max().strftime('%B %d, %Y')}
    📆  Años Cubiertos:    {df['Review_year'].nunique()}
    🗓️   Rango de Años:     {int(df['Review_year'].min())} - {int(df['Review_year'].max())}
    
    
    CONTENIDO
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    
    📝  Longitud Promedio:     {df['Review_length'].mean():.0f} caracteres
    📖  Palabras Promedio:     {df['Review_word_count'].mean():.0f} palabras
    ⬇️   Reseña más corta:     {df['Review_length'].min()} caracteres
    ⬆️   Reseña más larga:     {df['Review_length'].max():,} caracteres
    
    
    TOP 3 PELÍCULAS MEJOR VALORADAS
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """
    
    # Añadir top 3
    top_movies = movie_stats.reset_index().sort_values('Avg_Rating', ascending=False).head(3)
    for i, (idx, movie) in enumerate(top_movies.iterrows(), 1):
        stats_text += f"\n    {i}. {movie['Movie_name']}: {movie['Avg_Rating']:.2f}/10"
    
    stats_text += "\n\n\n    TOP 3 PELÍCULAS MÁS POLARIZANTES\n"
    stats_text += "    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
    
    # Añadir más polarizantes
    pol_movies = movie_stats.reset_index().sort_values('Std_Rating', ascending=False).head(3)
    for i, (idx, movie) in enumerate(pol_movies.iterrows(), 1):
        stats_text += f"\n    {i}. {movie['Movie_name']}: σ = {movie['Std_Rating']:.2f}"
    
    ax.text(0.5, 0.5, stats_text, transform=ax.transAxes,
            fontsize=12, verticalalignment='center', horizontalalignment='center',
            fontfamily='monospace',
            bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))
    
    stats_file = viz_folder / f'global_statistics_{timestamp}.png'
    plt.savefig(stats_file, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ Guardada: {stats_file.name}")
    
    # 7. TIMELINE DE REVIEWS POR PELÍCULA
    print("\n📊 Generando timeline de reviews...")
    
    fig, ax = plt.subplots(figsize=(16, 10))
    
    # Agrupar por película y mes
    df_timeline = df.copy()
    df_timeline['year_month'] = df_timeline['Review_date_parsed'].dt.to_period('M')
    timeline_data = df_timeline.groupby(['Movie_name', 'year_month']).size().reset_index(name='count')
    timeline_data['year_month'] = timeline_data['year_month'].dt.to_timestamp()
    
    # Plot para cada película
    for movie in df['Movie_name'].unique():
        movie_data = timeline_data[timeline_data['Movie_name'] == movie]
        ax.plot(movie_data['year_month'], movie_data['count'], 
                marker='o', linewidth=2, label=movie, alpha=0.7)
    
    ax.set_xlabel('Fecha', fontsize=12, fontweight='bold')
    ax.set_ylabel('Número de Reseñas', fontsize=12, fontweight='bold')
    ax.set_title('Timeline de Reseñas por Película (por Mes)', 
                 fontsize=16, fontweight='bold', pad=20)
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize=9)
    ax.grid(True, alpha=0.3)
    plt.xticks(rotation=45, ha='right')
    
    timeline_file = viz_folder / f'reviews_timeline_{timestamp}.png'
    plt.savefig(timeline_file, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close()
    print(f"  ✓ Guardada: {timeline_file.name}")
    
    print(f"\n✓ Todas las visualizaciones guardadas en: {viz_folder}/")
    
    return viz_folder


def save_clean_data(df, original_file):
    """
    Guarda el dataset limpio
    """
    print("\n" + "="*70)
    print("PASO 9: GUARDAR DATOS LIMPIOS")
    print("="*70)
    
    # Crear carpeta processed si no existe
    processed_folder = Path('data/processed')
    processed_folder.mkdir(parents=True, exist_ok=True)
    
    # Nombre del archivo limpio
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = processed_folder / f'reviews_clean_{timestamp}.csv'
    
    # Seleccionar columnas finales
    final_columns = [
        'Movie_name', 'Movie_year', 'imdb_id',
        'User_name', 
        'Review_title', 'Review_body',
        'Review_rating_clean',
        'Review_date', 'Review_date_parsed',
        'Review_year', 'Review_month', 'Review_day_of_week',
        'Review_length', 'Review_word_count'
    ]
    
    df_final = df[final_columns].copy()
    
    # Guardar
    df_final.to_csv(output_file, index=False)
    
    print(f"\n✓ Datos limpios guardados en: {output_file}")
    print(f"  • Filas: {len(df_final):,}")
    print(f"  • Columnas: {len(df_final.columns)}")
    print(f"  • Tamaño: {output_file.stat().st_size / 1024**2:.2f} MB")
    
    return output_file


def main():
    """
    Pipeline completo de preprocesamiento
    """
    print("\n" + "🔧 "*35)
    print("PREPROCESAMIENTO DE RESEÑAS DE IMDb")
    print("Estudio del Hype Bias - 10 Películas (2015-2024)")
    print("🔧 "*35)
    
    # 1. Cargar datos
    df, original_file = load_latest_reviews()
    
    # 2. Inspección inicial
    inspect_info = inspect_data(df)
    
    # 3. Limpieza de ratings
    df = clean_ratings(df)
    
    # 4. Parseo de fechas
    df = parse_dates(df)
    
    # 5. Manejo de valores faltantes
    df = handle_missing_values(df)
    
    # 6. Eliminación de duplicados
    df = remove_duplicates(df)
    
    # 7. Normalización de texto
    df = normalize_text(df)
    
    # 8. Generar estadísticas
    movie_stats = generate_statistics(df)
    
    # 8B. Crear visualizaciones
    viz_folder = create_visualizations(df, movie_stats)
    
    # 9. Guardar datos limpios
    output_file = save_clean_data(df, original_file)
    
    # Resumen final
    print("\n" + "="*70)
    print("✅ PREPROCESAMIENTO COMPLETADO")
    print("="*70)
    print(f"""
Archivo Original: {original_file.name}
Archivo Limpio: {output_file.name}
Visualizaciones: {viz_folder}/

Cambios Realizados:
  ✓ Ratings extraídos y convertidos a numéricos
  ✓ Fechas parseadas a datetime
  ✓ Valores faltantes manejados
  ✓ Duplicados eliminados
  ✓ Texto normalizado
  ✓ Columnas adicionales creadas (año, mes, longitud, etc.)
  ✓ 7 visualizaciones generadas (gráficos y tablas en PNG)
  
Dataset listo para análisis del Hype Bias! 🎬
    """)


if __name__ == '__main__':
    main()
