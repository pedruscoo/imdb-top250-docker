# AS-Proyecto

Proyecto de la asignatura de Administración de Sistemas 2025-2026

Autor: Gorka Piedra Barandiaran


## Introducción

La tarea propuesta es la de crear una aplicación web funcional con temática libre.

En mi caso he decidido crear una aplicación web sobre las mejores 250 películas según IMDb.

## Tareas

- [X] Desarrollar una aplicacion web.
  - [X] Usable desde un navegador.
  - [X] Los datos de la BBDD deben almacenarse fuera, en un contenedor.
- [X] Crear imágenes Docker propias.
  - [X] Se deben subir a Docker Hub.
- [X] Crear un entorno Docker Compose.
- [X] Despliegue Kubernetes equivalente
- [X] Incluir más funcionalidades en la aplicación mediante imágenes adicionales
- [X] Utilizar funcionalidades Docker/Kubernetes no vistas en clase

## Funcionamiento

### Docker

#### Clonar y desplegar
```bash
git clone https://github.com/pedruscoo/proyecto-Sysadmin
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


