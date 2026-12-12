#import flask functions
from flask import render_template, redirect, url_for, request, flash, session
#import the app
from app import app
#import the forms
from app.forms import LoginForm, EnquiryForm
#import the database functions
from app.db import query, execute
#import password checking
from werkzeug.security import check_password_hash
#import wraps for the decorator
from functools import wraps


#send users to login if not signed in
def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if not session.get('user_id'):
            flash('Please sign in to use your favourites.')
            return redirect(url_for('login'))
        return view(*args, **kwargs)
    return wrapped_view


#create an association for the URL /
@app.route('/')
#create an association for the URL /index
@app.route('/index')

#home page
def index():
    #featured animals
    animals = [
        {
            'name': 'Bella',
            'emoji': '🐕',
            'breed': 'Labrador cross',
            'age': '2 years',
            'location': 'Ballincollig'
        },
        {
            'name': 'Oscar',
            'emoji': '🐈',
            'breed': 'Domestic shorthair',
            'age': '4 years',
            'location': 'Cork City'
        },
        {
            'name': 'Murphy',
            'emoji': '🐕',
            'breed': 'Collie',
            'age': '8 months',
            'location': 'Mallow'
        },
        {
            'name': 'Clover',
            'emoji': '🐇',
            'breed': 'Lionhead rabbit',
            'age': '1 year',
            'location': 'Midleton'
        }
    ]

    return render_template('index.html', title='Home', animals=animals)

#create an association for the URL /about
@app.route('/about')

#about page
def about():
    return render_template('about.html', title='About Us')

#create an association for the URL /login
@app.route('/login', methods=['GET', 'POST'])

#login page
def login():
    #create the form
    form = LoginForm()

    #skip if already signed in
    if session.get('user_id'):
        return redirect(url_for('index'))

    if form.validate_on_submit():
        #find the user by email
        users = query("SELECT user_id, first_name, password_hash FROM users WHERE email = %s",
                      (form.email.data.strip().lower(),))

        #check the password against the hash
        if not users or not check_password_hash(users[0]['password_hash'], form.password.data):
            flash('Invalid email or password.')
            return redirect(url_for('login'))

        #save the user in the session
        session.clear()
        session['user_id'] = users[0]['user_id']
        session['first_name'] = users[0]['first_name']
        #remember me
        session.permanent = form.remember_me.data

        flash('Welcome back, ' + users[0]['first_name'] + '!')
        return redirect(url_for('index'))

    return render_template('login.html', title='Sign In', form=form)

#create an association for the URL /logout
@app.route('/logout')

#log out
def logout():
    session.clear()
    flash('You have been signed out.')
    return redirect(url_for('index'))

#create an association for the URL /animals
@app.route('/animals')

#browse page
def animals():
    #get the filters from the URL
    species = request.args.get('species', '')
    size = request.args.get('size', '')

    #only show animals not adopted
    sql = ("SELECT a.animal_id, a.name, a.species, a.breed, a.age_months, a.sex, a.size, "
           "a.good_with_kids, a.image_url, a.status, s.name AS shelter, s.town "
           "FROM animals a JOIN shelters s ON a.shelter_id = s.shelter_id "
           "WHERE a.status <> 'adopted'")
    params = []

    #species filter
    if species:
        sql += " AND a.species = %s"
        params.append(species)

    #size filter
    if size:
        sql += " AND a.size = %s"
        params.append(size)

    sql += " ORDER BY a.date_listed DESC, a.name"

    #run the query
    results = query(sql, params)

    #get the user's saved animals
    saved_ids = []
    if session.get('user_id'):
        saved = query("SELECT animal_id FROM favourites WHERE user_id = %s",
                      (session['user_id'],))
        saved_ids = [row['animal_id'] for row in saved]

    return render_template('animals.html', title='Browse Pets', animals=results,
                           species=species, size=size, saved_ids=saved_ids)

#create an association for the URL /enquiry
@app.route('/enquiry', methods=['GET', 'POST'])

#enquiry page
def enquiry():
    #create the form
    form = EnquiryForm()

    #fill the animal drop-down
    available = query("SELECT animal_id, name, breed FROM animals "
                      "WHERE status = 'available' ORDER BY name")
    form.animal.choices = [(a['animal_id'], a['name'] + ' (' + a['breed'] + ')') for a in available]

    if form.validate_on_submit():
        #check the user exists
        users = query("SELECT user_id, first_name FROM users WHERE email = %s",
                      (form.email.data.strip().lower(),))

        if not users:
            form.email.errors.append('No account found with that email.')
        else:
            #save the enquiry
            execute("INSERT INTO enquiries (user_id, animal_id, message) VALUES (%s, %s, %s)",
                    (users[0]['user_id'], form.animal.data, form.message.data))
            flash('Thanks ' + users[0]['first_name'] + ', your enquiry has been sent to the shelter!')
            return redirect(url_for('enquiry'))

    #10 most recent enquiries
    recent = query("SELECT u.first_name, a.name AS animal, e.status, "
                   "TO_CHAR(e.submitted_at, 'DD Mon YYYY') AS submitted "
                   "FROM enquiries e "
                   "JOIN users u ON e.user_id = u.user_id "
                   "JOIN animals a ON e.animal_id = a.animal_id "
                   "ORDER BY e.submitted_at DESC, e.enquiry_id DESC LIMIT 10")

    return render_template('enquiry.html', title='Adoption Enquiry', form=form, recent=recent)

#create an association for the URL /favourites
@app.route('/favourites')
@login_required

#favourites page
def favourites():
    saved = query("SELECT a.animal_id, a.name, a.breed, a.age_months, a.size, a.image_url, "
                  "a.status, s.name AS shelter, s.town, "
                  "TO_CHAR(f.saved_at, 'DD Mon YYYY') AS saved "
                  "FROM favourites f "
                  "JOIN animals a ON f.animal_id = a.animal_id "
                  "JOIN shelters s ON a.shelter_id = s.shelter_id "
                  "WHERE f.user_id = %s "
                  "ORDER BY f.saved_at DESC, f.favourite_id DESC",
                  (session['user_id'],))

    return render_template('favourites.html', title='My Favourites', favourites=saved)

#create an association for the URL /favourites/add/<animal_id>
@app.route('/favourites/add/<int:animal_id>', methods=['POST'])
@login_required

#add a favourite
def add_favourite(animal_id):
    #ON CONFLICT stops duplicates
    execute("INSERT INTO favourites (user_id, animal_id) VALUES (%s, %s) "
            "ON CONFLICT (user_id, animal_id) DO NOTHING",
            (session['user_id'], animal_id))
    flash('Added to your favourites.')
    #go back to the last page
    return redirect(request.referrer or url_for('animals'))

#create an association for the URL /favourites/remove/<animal_id>
@app.route('/favourites/remove/<int:animal_id>', methods=['POST'])
@login_required

#remove a favourite
def remove_favourite(animal_id):
    execute("DELETE FROM favourites WHERE user_id = %s AND animal_id = %s",
            (session['user_id'], animal_id))
    flash('Removed from your favourites.')
    return redirect(request.referrer or url_for('favourites'))
