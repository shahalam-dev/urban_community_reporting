# Community Urban Reporting System

A web app that lets residents report urban problems to their city council, and lets council staff track and resolve them. Built as the prototype for the SSE5204 / SWE5204 group project, supporting **UN SDG 11: Sustainable Cities and Communities**.

**Live demo:** https://saifhakeem.pythonanywhere.com

## What it does

**Citizens**
- Sign up and log in
- Report an issue: title, description, category (unsafe space, waste, accessibility), location text, GPS from the phone ("Use my location") and a photo
- See their own reports with photo thumbnails and live status (New, In progress, Resolved)
- Browse open community reports (without the reporter's name) and support one instead of sending it again; one vote per citizen, and it can be undone
- Get a suggestion of similar open reports within 200 meters while writing a new report
- Install it on a phone as an app (Progressive Web App)

**Council staff**
- Staff dashboard with every report, the citizen, photo, status and number of supporters
- Most supported reports first, with a "High priority" label from 3 supporters
- Filter by status and category, or sort by newest
- Map view of all reports, coloured by status
- Change a report's status; the citizen sees the update straight away

**Security**
- Login locks for 15 minutes after 5 wrong passwords
- At most 5 reports per citizen per hour, and 5 new accounts per device per hour
- HTTPS and secure cookies on the live site

**Integration**
- Staff-only JSON API at `/api/reports/` for a future mobile app or other council systems

## Tech stack

| Layer | Choice |
|---|---|
| Back end | Python, Django 6 |
| Database | SQLite |
| Front end | Django templates, responsive CSS, Leaflet + OpenStreetMap |
| Mobile | Progressive Web App (manifest + icon) |
| Packages | uv |
| Tests and CI | Django test runner, GitHub Actions |
| Hosting | PythonAnywhere |

## Run it locally

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/shahalam-dev/urban_community_reporting.git
cd urban_community_reporting
uv sync
uv run python manage.py migrate
uv run python manage.py createcachetable
uv run python manage.py createsuperuser
uv run python manage.py runserver
```

Open http://127.0.0.1:8000.

`createcachetable` creates the table that the login and sign-up limits use. Without it, the login page fails.

### Demo data

Creates the accounts `demo_citizen` and `demo_staff` and eight sample reports. Choose your own password:

```bash
uv run python manage.py seed_demo --password "choose-a-password"
```

Running it again updates the passwords and does not duplicate reports.

## Tests

```bash
uv run python manage.py test
```

Fourteen tests cover login protection and lockout, the hourly report limit, default report status, privacy of "My reports", hidden reporter names, supporting a report, nearby suggestions, staff-only pages and the API. GitHub Actions runs them on every push and pull request (`.github/workflows/tests.yml`).

## Configuration

Settings are read from environment variables, or from a `.env` file in the project folder (never committed):

| Variable | Purpose | Local default |
|---|---|---|
| `DJANGO_SECRET_KEY` | Secret key | development key |
| `DJANGO_DEBUG` | `True` or `False` | `True` |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names | `127.0.0.1,localhost` |

## Deployment (PythonAnywhere)

1. Clone the repo in a Bash console, create a Python 3.13 virtualenv and install `django pillow python-dotenv`.
2. Create `.env` with a new secret key, `DJANGO_DEBUG=False` and the site's host name.
3. Run `migrate`, `createcachetable`, `collectstatic` and `createsuperuser`.
4. Web tab: manual configuration, set the source code and virtualenv paths, point the WSGI file at `config.settings`, map `/static/` to `staticfiles` and `/media/` to `media`, then Reload.

To ship an update:

```bash
cd ~/urban_community_reporting && git pull
source .venv/bin/activate
python manage.py migrate
python manage.py collectstatic --noinput
```

Then press Reload on the Web tab.

## Main URLs

| URL | Who | Page |
|---|---|---|
| `/` | everyone | Redirects to the report form |
| `/accounts/signup/` | everyone | Create an account |
| `/report/new/` | logged in | Report an issue |
| `/my-reports/` | logged in | My reports |
| `/reports/` | logged in | Community reports, with Support button |
| `/reports/nearby/` | logged in | JSON list of open reports near a GPS point |
| `/staff/reports/` | staff | Staff dashboard |
| `/staff/map/` | staff | Map of all reports |
| `/api/reports/` | staff | JSON API |
| `/admin/` | admin | Django admin |

## How we built it

We worked in short iterations: one small feature at a time, tested and committed with a conventional message (`feat:`, `fix:`, `test:`, `ci:`, `style:`, `chore:`). Every change runs the automated tests in CI before it is merged, and deployment is a `git pull` and reload. This mirrors the hybrid Agile and DevOps approach recommended in our group report.

## Team

- [@saifhakeem](https://github.com/saifhakeem)
- [@shahalam-dev](https://github.com/shahalam-dev)

Course: SSE5204 / SWE5204 Software Development Methodology.
