# CineData - Catálogo de Películas IMDb

Trabajo hecho por Gorka Piedra
##  Despliegue Rápido (Copiar y Pegar)

### 1. Clonar y desplegar
git clone https://github.com/pedruscoo/proyecto-Sysadmin
cd proyecto-Sysadmin
docker compose up -d

### Cargar datos(por primera vez)
docker compose exec flask-app pip install pandas
docker compose exec flask-app python /data/import_data.py

### Acceder a la aplicación
Abrir en navegador: http://localhost
