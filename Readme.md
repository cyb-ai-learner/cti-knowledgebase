# Local CTI Knowledge Base

A locally hosted Cyber Threat Intelligence knowledge base built with Django, PostgreSQL, Django REST Framework, and Docker Compose. It imports MITRE ATT&CK and CAPEC STIX data plus a local glossary, and provides HTML pages and read-only JSON APIs.

## Features

- Enterprise ATT&CK matrix, pattern list, and technique details
- CAPEC pattern list and details
- Searchable, paginated glossary
- Read-only, paginated APIs for ATT&CK patterns, CAPEC, and glossary
- Django admin for managing and inspecting records
- PostgreSQL data stored locally under `data/postgres`
- WhiteNoise-served static files

The current interface uses server-rendered Django templates. HTMX partial interactions from the architecture sketch have not been implemented.

## Implementation sequence

The application was assembled in these stages:

1. Scaffold the Django project and `intel` app, then configure PostgreSQL and Django through Docker Compose and environment variables.
2. Define the STIX and glossary models, create migrations, and add management commands for loading the local JSON datasets.
3. Add dashboard, ATT&CK matrix/list/detail, CAPEC list/detail, and searchable glossary pages.
4. Add read-only paginated API endpoints for ATT&CK patterns, CAPEC, and glossary.
5. Add the shared base template and stylesheet, then collect static assets and check the Django configuration.

## Requirements

- Windows with Docker Desktop installed and running
- Docker Compose v2 (`docker compose`)
- The project data files listed below

The application and PostgreSQL run in containers; installing Django into a host Python environment is not required for the Docker workflow.

## Project data

Place the STIX bundles at these exact paths:

```text
data/stix_bundles/enterprise-attack.json
data/stix_bundles/capec.json
```

These are the MITRE Enterprise ATT&CK and CAPEC STIX bundle JSON files. The import command reads them from those paths inside the container.
Obtain current bundles from the official MITRE ATT&CK STIX data and MITRE CTI projects, and keep the filenames shown above.

Glossary data is read from JSON files in:

```text
data/glossary/
```

Each glossary file must contain a JSON list. Entries use `name` and `description` (or `term` and `definition`), and may include `source`, `category`, `type`, and a list of string `tags`. The importer accepts identical duplicate `(term, category)` entries but stops on conflicting duplicates.

## Initial setup

Run these commands from the project root in PowerShell.

### 1. Configure environment variables

Create a root-level `.env` file. Do not commit this file or share its secret values.

```dotenv
POSTGRES_DB=cti_knowledgebase
POSTGRES_USER=cti_user
POSTGRES_PASSWORD=replace-with-a-strong-local-password
POSTGRES_HOST=db
POSTGRES_PORT=5432
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DJANGO_DEBUG=false
```

`POSTGRES_HOST` must be `db` when Django connects to PostgreSQL from the web container. `localhost` refers to the web container itself, not the database container.

### 2. Start the services

```powershell
docker compose up --build -d
docker compose ps
```

Compose starts PostgreSQL and the Django web service. The web service waits for the database health check, then runs `collectstatic` and Django's development server. The app is bound to the local machine at `127.0.0.1:8000`.

### 3. Create database tables

```powershell
docker compose exec web python manage.py migrate
```

Model changes should be followed by migrations as appropriate:

```powershell
docker compose exec web python manage.py makemigrations
docker compose exec web python manage.py migrate
```

### 4. Import CTI and glossary data

Ensure the JSON files described under [Project data](#project-data) are present, then run:

```powershell
docker compose exec web python manage.py load_stix
docker compose exec web python manage.py load_glossary
```

Both import commands can be re-run to update existing records. In the initial data load, the project imported 26,698 Enterprise ATT&CK objects, 2,666 CAPEC objects, and 240 glossary terms; counts can vary with source data updates.

### 5. Create an admin account

```powershell
docker compose exec web python manage.py createsuperuser
```

Follow the prompts to set the account credentials.

### 6. Check the application

```powershell
docker compose exec web python manage.py check
```

Open the site in a browser:

- Dashboard: <http://127.0.0.1:8000/>
- Django admin: <http://127.0.0.1:8000/admin/>

## Pages and API endpoints

| Purpose | Path |
| --- | --- |
| Dashboard | `/` |
| Enterprise ATT&CK matrix | `/attack/` |
| Enterprise ATT&CK patterns | `/attack/patterns/` |
| ATT&CK technique detail | `/attack/techniques/<id>/` |
| CAPEC patterns | `/capec/` |
| CAPEC detail | `/capec/<id>/` |
| Glossary and search | `/glossary/` |
| ATT&CK patterns API | `/api/v1/attack-patterns/` |
| CAPEC API | `/api/v1/capec/` |
| Glossary API | `/api/v1/glossary/` |

The glossary search accepts a `q` query parameter in the HTML interface. The APIs use Django REST Framework pagination and support its configured search filters, for example `/api/v1/attack-patterns/?search=phishing`.

## Static files

The shared template is `backend/templates/base.html`, and the stylesheet is `backend/static/css/app.css`. The Compose startup command automatically runs `collectstatic`. To collect static files manually after changing them:

```powershell
docker compose exec web python manage.py collectstatic --noinput
```

## Logging

Django and application logs are written to `backend/logs/django.log` and also sent to the web container's console. The log file rotates at 5 MB and keeps up to five backups. Request/server errors and logs emitted by the `intel` app are included.

Read recent file entries in PowerShell:

```powershell
Get-Content backend\logs\django.log -Tail 100
```

Follow container output, including startup and management-command messages:

```powershell
docker compose logs -f web
```

The generated log directory is excluded from Git.

## Useful operations

View service status and logs:

```powershell
docker compose ps
docker compose logs -f web
docker compose logs -f db
```

Restart Django (its startup command runs `collectstatic` again):

```powershell
docker compose restart web
```

Stop the services:

```powershell
docker compose down
```

The PostgreSQL data directory is bind-mounted at `data/postgres`, so stopping the containers does not remove the local database files.

## Troubleshooting

- **Django cannot connect to PostgreSQL:** confirm the `.env` file exists and `POSTGRES_HOST=db`. Check that the database service is healthy with `docker compose ps`.
- **An import command cannot find its input:** check the bundle filenames and glossary JSON directory under `data/`.
- **Static files are missing or stale:** run `docker compose exec web python manage.py collectstatic --noinput`, then refresh the page.
- **Inspect a web-service error:** use `docker compose logs -f web`.

## Main implementation files

- `docker-compose.yaml`: PostgreSQL and Django services, mounts, health check, and local port binding
- `backend/config/settings.py`: Django, database, templates, static files, and REST framework configuration
- `backend/intel/models.py`: STIX object and glossary models
- `backend/intel/management/commands/load_stix.py`: STIX bundle importer
- `backend/intel/management/commands/load_glossary.py`: glossary importer
- `backend/intel/views.py` and `backend/intel/api_views.py`: HTML and API views
- `backend/intel/templates/intel/`: app pages
- `backend/templates/base.html` and `backend/static/css/app.css`: shared page shell and styling
