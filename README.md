# CineData - Catálogo de Películas IMDb

Autor: Gorka Piedra Barandiaran
##  Despliegue Rápido 

### Clonar y desplegar
git clone https://github.com/pedruscoo/proyecto-Sysadmin
cd proyecto-Sysadmin
docker compose up -d

### Cargar datos(por primera vez)
docker compose exec flask-app pip install pandas
docker compose exec flask-app python /data/import_data.py

### Acceder a la aplicación
Abrir en navegador: http://localhost
