import os
import psycopg2
import redis
import json
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

# Configuración de Redis (servicio adicional - solo cache)
try:
    redis_client = redis.Redis(
        host='redis',
        port=6379, 
        db=0, 
        decode_responses=True,
        socket_connect_timeout=5,
        retry_on_timeout=True
    )
    redis_client.ping()
    print("✅ Conectado a Redis exitosamente")
except redis.ConnectionError as e:
    print(f"❌ Error conectando a Redis: {e}")
    print("⚠️  Continuando sin cache de Redis")
    redis_client = None

# Conexión a PostgreSQL (BASE DE DATOS PRINCIPAL - obligatorio)
def get_db_connection():
    try:
        with open('/run/secrets/db_username', 'r') as f:
            db_user = f.read().strip()
        with open('/run/secrets/db_password', 'r') as f:
            db_password = f.read().strip()
        with open('/run/secrets/db_name', 'r') as f:
            db_name = f.read().strip()
        print(f"Using secrets: user={db_user}, db={db_name}")
    except FileNotFoundError as e:
        # Fallback para desarrollo sin secrets
        db_user = 'movieuser'
        db_password = 'moviepass123'
        db_name = 'moviesdb'
        print(f"Using fallback: {e}")
    
    # CONEXIÓN PRINCIPAL A POSTGRESQL
    conn = psycopg2.connect(
        host='postgres',
        database=db_name,
        user=db_user,
        password=db_password
    )
    return conn

@app.route('/')
def index():
    """Página principal - siempre sirve desde PostgreSQL"""
    return render_template('index.html')

@app.route('/movies')
def list_movies():
    """Lista de películas - PostgreSQL como PRINCIPAL, Redis como cache"""
    page = request.args.get('page', 1, type=int)
    cache_key = f"movies_page_{page}"
    
    # PRIMERO: Verificar cache (Redis - servicio adicional)
    if redis_client:
        cached_data = redis_client.get(cache_key)
        if cached_data:
            print("✅ Sirviendo desde cache")
            return jsonify(json.loads(cached_data))
    
    # SEGUNDO: Consultar PostgreSQL (BASE DE DATOS PRINCIPAL)
    print("🔍 Consultando PostgreSQL...")
    per_page = 20
    offset = (page - 1) * per_page
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Contar total de películas desde PostgreSQL
    cur.execute('SELECT COUNT(*) FROM movies')
    total_movies = cur.fetchone()[0]
    
    # Obtener películas paginadas desde PostgreSQL
    cur.execute('''
        SELECT rank, title, year, rating, duration, genres, certificate, description, image_url 
        FROM movies 
        ORDER BY rank ASC 
        LIMIT %s OFFSET %s
    ''', (per_page, offset))
    
    movies = []
    for row in cur.fetchall():
        movies.append({
            'rank': row[0],
            'title': row[1],
            'year': row[2],
            'rating': float(row[3]) if row[3] is not None else None,  # Convertir Decimal
            'duration': row[4],
            'genres': row[5],
            'certificate': row[6],
            'description': row[7],
            'image_url': row[8]
        })
    
    cur.close()
    conn.close()
    
    result = {
        'movies': movies,
        'total_pages': (total_movies + per_page - 1) // per_page,
        'current_page': page,
        'total_movies': total_movies
    }
    
    # TERCERO: Guardar en cache (Redis - servicio adicional OPCIONAL)
    if redis_client:
        redis_client.setex(cache_key, 300, json.dumps(result))
    
    return jsonify(result)

@app.route('/movies/<int:rank>')
def movie_detail(rank):
    """Detalles de película - SOLO PostgreSQL (sin cache)"""
    conn = get_db_connection()  # PostgreSQL principal
    cur = conn.cursor()
    
    cur.execute('''
        SELECT rank, title, year, rating, duration, genres, certificate, description, imdb_url, image_url 
        FROM movies 
        WHERE rank = %s
    ''', (rank,))
    
    movie_data = cur.fetchone()
    cur.close()
    conn.close()
    
    if movie_data:
        movie = {
            'rank': movie_data[0],
            'title': movie_data[1],
            'year': movie_data[2],
            'rating': float(movie_data[3]) if movie_data[3] is not None else None,
            'duration': movie_data[4],
            'genres': movie_data[5],
            'certificate': movie_data[6],
            'description': movie_data[7],
            'imdb_url': movie_data[8],
            'image_url': movie_data[9]
        }
        return render_template('movie.html', movie=movie)
    else:
        return "Película no encontrada", 404

@app.route('/search')
def search_movies():
    """Búsqueda de películas - SOLO PostgreSQL (sin cache)"""
    query = request.args.get('q', '')
    genre = request.args.get('genre', '')
    
    conn = get_db_connection()  # PostgreSQL principal
    cur = conn.cursor()
    
    sql = 'SELECT rank, title, year, rating, duration, genres FROM movies WHERE 1=1'
    params = []
    
    if query:
        sql += ' AND title ILIKE %s'
        params.append(f'%{query}%')
    
    if genre:
        sql += ' AND genres ILIKE %s'
        params.append(f'%{genre}%')
    
    sql += ' ORDER BY rank ASC LIMIT 50'
    
    cur.execute(sql, params)
    movies = []
    for row in cur.fetchall():
        movies.append({
            'rank': row[0],
            'title': row[1],
            'year': row[2],
            'rating': float(row[3]) if row[3] is not None else None,  # Convertir Decimal
            'duration': row[4],
            'genres': row[5]
        })
    
    cur.close()
    conn.close()
    
    return jsonify({'movies': movies})

@app.route('/recommendations/<int:rank>')
def get_recommendations(rank):
    """Recomendaciones - SOLO PostgreSQL (sin cache)"""
    try:
        conn = get_db_connection()  # PostgreSQL principal
        cur = conn.cursor()
        
        # Obtener géneros de la película actual desde PostgreSQL
        cur.execute('SELECT genres FROM movies WHERE rank = %s', (rank,))
        result = cur.fetchone()
        
        if not result:
            return jsonify({'recommendations': []})
        
        current_genres = result[0] or ""
        
        # Extraer géneros individuales
        genre_list = []
        if current_genres and current_genres != 'nan':
            genre_list = [genre.strip() for genre in current_genres.split(',')]
        
        # Si no hay géneros, devolver películas populares desde PostgreSQL
        if not genre_list:
            cur.execute('''
                SELECT rank, title, year, rating, genres, image_url 
                FROM movies 
                WHERE rank != %s
                ORDER BY rating DESC 
                LIMIT 4
            ''', (rank,))
        else:
            # Buscar películas con géneros similares desde PostgreSQL
            recommendations = []
            for genre in genre_list[:2]:
                cur.execute('''
                    SELECT rank, title, year, rating, genres, image_url 
                    FROM movies 
                    WHERE genres LIKE %s AND rank != %s
                    ORDER BY rating DESC 
                    LIMIT 5
                ''', (f'%{genre}%', rank))
                
                for row in cur.fetchall():
                    recommendations.append({
                        'rank': row[0],
                        'title': row[1],
                        'year': row[2],
                        'rating': float(row[3]) if row[3] is not None else None,  # Convertir Decimal
                        'genres': row[4],
                        'image_url': row[5]
                    })
            
            # Eliminar duplicados y limitar a 4 recomendaciones
            unique_recommendations = []
            seen_ranks = set()
            
            for movie in recommendations:
                if movie['rank'] not in seen_ranks and len(unique_recommendations) < 4:
                    unique_recommendations.append(movie)
                    seen_ranks.add(movie['rank'])
            
            cur.close()
            conn.close()
            return jsonify({'recommendations': unique_recommendations})
        
        # Para el caso sin géneros
        recommendations = []
        for row in cur.fetchall():
            recommendations.append({
                'rank': row[0],
                'title': row[1],
                'year': row[2],
                'rating': float(row[3]) if row[3] is not None else None,  # Convertir Decimal
                'genres': row[4],
                'image_url': row[5]
            })
        
        cur.close()
        conn.close()
        return jsonify({'recommendations': recommendations})
        
    except Exception as e:
        print(f"Error en recomendaciones: {e}")
        return jsonify({'recommendations': []}), 500

@app.route('/health')
def health():
    """Health check - verifica conexiones"""
    # Verificar PostgreSQL (PRINCIPAL)
    try:
        conn = get_db_connection()
        cur = conn.cursor()
        cur.execute('SELECT 1')
        cur.close()
        conn.close()
        postgres_status = "healthy"
    except Exception as e:
        postgres_status = f"error: {e}"
    
    # Verificar Redis (ADICIONAL - opcional)
    redis_status = "healthy" if redis_client and redis_client.ping() else "unavailable"
    
    return jsonify({
        'status': 'healthy',
        'postgres': postgres_status,
        'redis': redis_status
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)