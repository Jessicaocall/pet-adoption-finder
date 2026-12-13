# Pet Adoption Finder

**INFO8021 DevOps Strategy and Automation** – Jessica O'Callaghan (R00245879)

Pet Adoption Finder is a Flask web service that brings animals from rescue
shelters around Cork into one place. Adopters can browse and filter animals,
sign in, save favourites and send an adoption enquiry to the shelter.
The data is stored in a PostgreSQL database.

![CI Pipeline](https://github.com/Jessicaocall/pet-adoption-finder/actions/workflows/ci.yml/badge.svg)

## Features
| # | Feature | Branch | Routes |
|---|---|---|---|
| – | Basic web service – Home and About Us pages | `main` | `/`, `/about` |
| 1 | Browse Pets – lists animals from the database with species and size filters | `feature/browse-animals` | `/animals` |
| 2 | Adoption Enquiry – saves enquiries to the database and shows recent enquiries | `feature/adoption-enquiry` | `/enquiry` |
| 3 | User Login – sign in/out with hashed password checking and sessions | `feature/user-login` | `/login`, `/logout` |
| 4 | Favourites – signed-in users save and remove pets on a shortlist | `feature/favourites` | `/favourites`, `/favourites/add/<id>`, `/favourites/remove/<id>` |
| – | Automation – pytest suite, GitHub Actions pipeline, Dockerfile | `feature/automation` | – |

Demo login: `maeve.fitzgerald@example.com` / `Password123!`

## Technologies
| Area | Technology |
|---|---|
| Language | Python 3.13 |
| Back end | Flask 3.1, Flask-WTF 1.3 (forms + CSRF protection) |
| Database | PostgreSQL 18, psycopg2 |
| Front end | HTML, CSS, Jinja2 templates |
| Testing | pytest |
| Version control | Git + GitHub |
| CI/CD pipeline | GitHub Actions (`.github/workflows/ci.yml`) |
| Containerisation | Docker, Docker Compose, gunicorn |

## Project structure
```
pet-adoption-finder/
├── .github/workflows/ci.yml   (CI pipeline)
├── app/
│   ├── static/style.css
│   ├── templates/             (base, index, about, animals, enquiry, login, favourites)
│   ├── __init__.py            (creates the Flask app)
│   ├── db.py                  (connects Flask to PostgreSQL)
│   ├── forms.py               (WTForms classes)
│   └── routes.py              (one function per page)
├── data/                      (CSV files used to populate the database)
├── tests/                     (pytest tests - one file per feature)
├── config.py                  (settings, read from environment variables)
├── initialise_db.py           (creates the database and tables)
├── populate_db.py             (fills the tables with data, hashes passwords)
├── schema.sql                 (SQL for the tables and relationships)
├── petfinder.py               (entry point)
├── requirements.txt           (production packages)
├── requirements-dev.txt       (adds pytest)
├── Dockerfile
├── docker-compose.yml
└── pytest.ini
```

## How to run locally
1. Install PostgreSQL 18 (user `postgres`, password `postgres`, port `5432`).
2. Open a terminal in this folder and run:
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
python initialise_db.py
python populate_db.py
flask run
```
3. Open http://127.0.0.1:5000

## Run the tests
```
pytest -v
```
The route tests replace the database with a fake one, so they run without PostgreSQL.
`tests/test_database.py` checks the real database and is skipped if PostgreSQL is not running.

## Run with Docker (production)
First copy `.env.example` to `.env` and put in your own username and password.
The `.env` file is in `.gitignore`, so it is never uploaded to GitHub.
```
docker compose up --build
```
This starts PostgreSQL 18 and the web service (gunicorn), creates and fills the
database automatically, and serves the site on http://localhost:8000

## Database
Five tables: `shelters`, `users`, `animals`, `favourites` and `enquiries`, linked by
six foreign keys. Passwords are hashed with Werkzeug before they are saved.
The sample data in the `data` folder is fictional and was generated with AI for testing.
