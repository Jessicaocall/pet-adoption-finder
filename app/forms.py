#import web elements from WTF
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SubmitField, SelectField, TextAreaField
from wtforms.validators import DataRequired, Length

#login form
class LoginForm(FlaskForm):
    email = StringField('Email', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    remember_me = BooleanField('Remember Me')
    submit = SubmitField('Sign In')

#adoption enquiry form
class EnquiryForm(FlaskForm):
    email = StringField('Your registered email', validators=[DataRequired()])
    #animals are added in routes.py
    animal = SelectField('Animal', coerce=int, validators=[DataRequired()])
    message = TextAreaField('Message to the shelter', validators=[DataRequired(), Length(max=500)])
    submit = SubmitField('Send Enquiry')
