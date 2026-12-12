#import os to read environment variables
import os

#settings for the app, read from environment variables
class Config:
    #secret key
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'P3T4D0PT10N'

    #database connection details
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_PORT = int(os.environ.get('DB_PORT', 5432))
    DB_USER = os.environ.get('DB_USER', 'postgres')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', 'postgres')
    #database name
    DB_NAME = os.environ.get('DB_NAME', 'pet_adoption_finder')
