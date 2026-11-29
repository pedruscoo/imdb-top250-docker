# IMDb Top 250 — Arquitectura Cloud-Native con Docker y Kubernetes

**Autor:** Gorka Piedra Barandiaran

## Introducción

Aplicación web fullstack sobre las **250 mejores películas según IMDb**, está montada como una arquitectura de 4 servicios con **Docker Compose** y cuenta con su despliegue equivalente en **Kubernetes**.

## Qué incluye el proyecto

* **Aplicación web y API (Flask + Nginx):** Nginx funciona como proxy inverso delante de una aplicación en Flask que sirve las vistas HTML y endpoints JSON para el catálogo paginado, búsqueda por título/género y recomendaciones.
* **Base de datos y caché (PostgreSQL + Redis):** Almacenamiento en PostgreSQL con volúmenes persistentes y caché en memoria con Redis para acelerar las consultas.
* **Docker Compose:** Imagen propia de Flask subida a Docker Hub junto a contenedores de Nginx, PostgreSQL y Redis, comunicados en una red interna y con credenciales gestionadas mediante secrets.
* **Kubernetes:** Despliegue equivalente con Namespace, Deployments, Services, PersistentVolumeClaim, ConfigMaps, Secrets e Ingress.

## Funcionamiento

### Docker

#### Clonar y desplegar
```bash
git clone https://github.com/pedruscoo/imdb-top250-docker
cd proyecto-Sysadmin
docker compose up -d
```

#### Cargar datos (por primera vez)
```bash
docker compose exec flask-app pip install pandas
docker compose exec flask-app python /data/import_data.py
```
#### Acceder a la aplicación
Abrir en navegador: http://localhost

### Kubernetes

#### Iniciar el cluster

```bash
minikube start
```


#### Crear los objetos
```bash
kubectl apply -f k8s/
```
Si hubiese un problema es que Kubernetes aplica los archivos en orden alfabético, y el namespace se crea después de que otros recursos lo necesitan, entonces se necesita apliar los archivos en un orden específico.

```bash
# 1. Aplicar namespace primero
kubectl apply -f k8s/namespace.yaml

# 2. Aplicar persistencia y configuraciones
kubectl apply -f k8s/pvc-db.yaml
kubectl apply -f k8s/configmap-secrets.yaml

# 3. Aplicar servicios
kubectl apply -f k8s/service-db.yaml
kubectl apply -f k8s/service-redis.yaml
kubectl apply -f k8s/service-flask.yaml
kubectl apply -f k8s/service-web.yaml

# 4. Aplicar deployments
kubectl apply -f k8s/deployment-db.yaml
kubectl apply -f k8s/deployment-redis.yaml
kubectl apply -f k8s/deployment-flask.yaml
kubectl apply -f k8s/deployment-web.yaml

# 5. Aplicar ingress
kubectl apply -f k8s/ingress.yaml
```
#### Obtener IP
```bash
minikube start
```
#### Acceder a la aplicación
Abrir en navegador: http://[IP]


