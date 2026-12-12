#import os to allow for interaction with environment variables in the operating system
import os

#create class to hold config data for web service
#every setting can be overridden with an environment variable, so the same code
#runs on a laptop, in the GitHub Actions pipeline and inside a Docker container
class Config:
    #define secret key - set SECRET_KEY in production so it is not in the code
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'P3T4D0PT10N'

    #PostgreSQL 18 connection details (defaults match a local install)
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = int(os.environ.get('DB_PORT', 5432))
    DB_USER = os.environ.get('DB_USER', 'postgres')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'postgres')
    #name of the database created by initialise_db.py
    DB_NAME = os.environ.get('DB_NAME', 'pet_adoption_finder')
