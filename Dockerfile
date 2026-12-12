# Dockerfile - builds a production image of Pet Adoption Finder
# Build:  docker build -t pet-adoption-finder .
# Run:    docker compose up   (starts the app and a PostgreSQL 18 database)

# start from a small official Python image
FROM python:3.13-slim

# do not write .pyc files and show Python output straight away in the logs
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

# all app files live in /app inside the container
WORKDIR /app

# install the packages first so Docker can cache this layer between builds
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# copy the rest of the project (files in .dockerignore are left out)
COPY . .

# run as a normal user rather than root for security
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

# gunicorn is a production web server - the Flask dev server is not used here
EXPOSE 8000
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "2", "petfinder:app"]
