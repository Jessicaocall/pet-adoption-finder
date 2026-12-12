#import from package Flask
from flask import Flask
#import config from Config
from config import Config
#import CSRF protection
from flask_wtf.csrf import CSRFProtect

#create the Flask app
app = Flask(__name__)

#load the settings from Config
app.config.from_object(Config)

#turn on CSRF protection for all forms
csrf = CSRFProtect(app)

#import the routes
from app import routes
