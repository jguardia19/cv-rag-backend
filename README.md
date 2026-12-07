# CV RAG Backend

API REST independiente para la base de un futuro sistema RAG especializado en un perfil profesional. Esta entrega cubre la fundación: configuración, health check, documentación OpenAPI y pruebas locales.

## Requisitos

- Python 3.12
- Git Bash
- [Postman](https://www.postman.com/downloads/) para las pruebas funcionales

## Instalación

Desde la raíz del repositorio: Powershell

```bash
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements-dev.txt
Copy-Item .env.example .env
```

`requirements.txt` contiene las dependencias de ejecución. `requirements-dev.txt` añade Pytest, HTTPX y Ruff. `.venv` y `.env` no se versionan.

## Configuración

Las variables se leen con Pydantic Settings. El archivo opcional `.env` no sustituye a las variables ya definidas en el proceso.

| Variable | Default | Uso |
| --- | --- | --- |
| `APP_NAME` | `CV RAG Backend` | Nombre del servicio y título de OpenAPI |
| `APP_VERSION` | `0.1.0` | Versión informada por el health check |
| `APP_ENV` | `development` | Entorno informado por el health check |
| `APP_HOST` | `127.0.0.1` | Host de Uvicorn |
| `APP_PORT` | `8000` | Puerto de Uvicorn |
| `APP_DEBUG` | `true` | Activa el modo debug y la recarga de Uvicorn |

## Ejecución

Con el entorno virtual activo y el servidor escuchando solo en local:

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

El mismo arranque, tomando host, puerto y recarga desde la configuración:

```bash
python -m app.main
```

Si `APP_PORT` ya está ocupado, elige otro puerto en `.env` y usa ese mismo origen en `base_url`.

- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc
- OpenAPI: http://127.0.0.1:8000/openapi.json
- Health check: http://127.0.0.1:8000/api/v1/health

Respuesta esperada con la configuración inicial:

```json
{
  "status": "ok",
  "service": "CV RAG Backend",
  "version": "0.1.0",
  "environment": "development"
}
```

## Pruebas

Automatizadas, sin levantar el servidor:

```bash
python -m pytest
```

Funcionales en Postman:

1. Importar `postman/cv-rag-backend.postman_collection.json`.
2. Importar `postman/local.postman_environment.json`.
3. Seleccionar el entorno **Local** (`base_url` = `http://127.0.0.1:8000`).
4. Arrancar la API y ejecutar la colección.

La misma colección está en formato local de Postman, bajo `postman/collections/cv-rag-backend/`, con el entorno `postman/environments/Local.environment.yaml`.

## Calidad

```bash
python -m ruff check app tests
python -m ruff format --check app tests
```

Para aplicar el formato:

```bash
python -m ruff format app tests
```

## Estructura

```text
app/
    main.py
    api/v1/
    core/config.py
tests/
docs/
postman/
```
