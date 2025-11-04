# data/import_data.py
import pandas as pd
import psycopg2

def import_movies():
    print("Leyendo dataset IMDb Top 250...")
    
    # Leer el dataset
    try:
        df = pd.read_csv('data/imdb_top_250.csv')
        print(f"Dataset cargado: {len(df)} películas encontradas")
    except Exception as e:
        print(f"Error leyendo el archivo: {e}")
        return

    # Conectar a PostgreSQL
    try:
        conn = psycopg2.connect(
            host='localhost',
            database='moviesdb',
            user='movieuser',
            password='moviepass123',
            port=5432
        )
        cur = conn.cursor()
        print("Conectado a la base de datos")
    except Exception as e:
        print(f"Error conectando a la base de datos: {e}")
        return

    # Insertar datos
    successful = 0
    
    for index, row in df.iterrows():
        try:
            cur.execute('''
                INSERT INTO movies (rank, title, year, rating, duration, genres, certificate, description, imdb_url, image_url)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                ON CONFLICT (rank) DO NOTHING
            ''', (
                int(row['Rank']),
                str(row['Title']),
                int(row['Year']),
                float(row['Rating']),
                str(row['Duration']),
                str(row['Genres']),
                str(row['Certificate']),
                str(row['Description']),
                str(row['IMDb URL']),
                str(row['Image URL'])
            ))
            successful += 1
            
        except Exception as e:
            print(f"Error con película {row['Rank']}: {e}")
            continue
    
    conn.commit()
    cur.close()
    conn.close()
    print(f"Importación completada! Películas insertadas: {successful}/250")

if __name__ == '__main__':
    import_movies()
