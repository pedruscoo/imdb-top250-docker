# flask-app/app.py
import os
import psycopg2
from flask import Flask, render_template, request, jsonify

app = Flask(__name__)

def get_db_connection():
    conn = psycopg2.connect(
        host='postgres',
        database='moviesdb',
        user='movieuser',
        password='moviepass123'
    )
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/movies')
def list_movies():
    page = request.args.get('page', 1, type=int)
    per_page = 20
    offset = (page - 1) * per_page
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    # Contar total de películas
    cur.execute('SELECT COUNT(*) FROM movies')
    total_movies = cur.fetchone()[0]
    
    # Obtener películas paginadas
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
            'rating': row[3],
            'duration': row[4],
            'genres': row[5],
            'certificate': row[6],
            'description': row[7],
            'image_url': row[8]
        })
    
    cur.close()
    conn.close()
    
    return jsonify({
        'movies': movies,
        'total_pages': (total_movies + per_page - 1) // per_page,
        'current_page': page,
        'total_movies': total_movies
    })

@app.route('/movies/<int:rank>')
def movie_detail(rank):
    conn = get_db_connection()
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
            'rating': movie_data[3],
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
    query = request.args.get('q', '')
    genre = request.args.get('genre', '')
    
    conn = get_db_connection()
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
            'rating': row[3],
            'duration': row[4],
            'genres': row[5]
        })
    
    cur.close()
    conn.close()
    
    return jsonify({'movies': movies})

@app.route('/health')
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
