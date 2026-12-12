#import from package Flask
from flask import Flask
#import config from Config
from config import Config
#import CSRFProtect to protect every POST request from cross-site request forgery
from flask_wtf.csrf import CSRFProtect

#create an app variable to store the __name__ passed from the Flask class
app = Flask(__name__)

#request Flask to read and apply Config class
app.config.from_object(Config)

#turn on CSRF protection for every form that posts data, including the
#favourite buttons which are plain HTML forms rather than WTForms classes
csrf = CSRFProtect(app)

#import routes module from the app package
from app import routes
