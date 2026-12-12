#import render_template, redirect, url_for, request and flash functions from flask
from flask import render_template, redirect, url_for, request, flash, session
#import app variable from app package
from app import app
#import LoginForm and EnquiryForm classes from our forms.py file
from app.forms import LoginForm, EnquiryForm
#import the query and execute functions from our db.py file
from app.db import query, execute
#import check_password_hash to compare a typed password with the stored hash
from werkzeug.security import check_password_hash
#import wraps so the login_required decorator keeps the name of the route it wraps
from functools import wraps


#decorator that sends visitors to the login page if they are not signed in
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

#create the index page to display the animals waiting for a home
def index():
    #create a list of dictionaries to hold the animal information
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

#create the about page
def about():
    return render_template('about.html', title='About Us')

#create an association for the URL /login
@app.route('/login', methods=['GET', 'POST'])

#create the login page to display web form for user
def login():
    #create an instance of a loginform obj and store in a variable called form
    form = LoginForm()

    #if the user is already signed in there is no need to show the form again
    if session.get('user_id'):
        return redirect(url_for('index'))

    if form.validate_on_submit():
        #look up the user by email - emails are stored in lower case
        users = query("SELECT user_id, first_name, password_hash FROM users WHERE email = %s",
                      (form.email.data.strip().lower(),))

        #check_password_hash compares the typed password with the stored hash,
        #so the real password is never stored or compared as plain text
        if not users or not check_password_hash(users[0]['password_hash'], form.password.data):
            flash('Invalid email or password.')
            return redirect(url_for('login'))

        #save the user in the session so other pages know who is signed in
        session.clear()
        session['user_id'] = users[0]['user_id']
        session['first_name'] = users[0]['first_name']
        #remember me keeps the session after the browser is closed
        session.permanent = form.remember_me.data

        flash('Welcome back, ' + users[0]['first_name'] + '!')
        return redirect(url_for('index'))

    return render_template('login.html', title='Sign In', form=form)

#create an association for the URL /logout
@app.route('/logout')

#sign the user out by clearing the session
def logout():
    session.clear()
    flash('You have been signed out.')
    return redirect(url_for('index'))

#create an association for the URL /animals
@app.route('/animals')

#create the browse page to display animals from the database with filters
def animals():
    #read the filter choices from the URL e.g. /animals?species=dog&size=small
    species = request.args.get('species', '')
    size = request.args.get('size', '')

    #build the SQL query - only show animals that are not adopted yet
    sql = ("SELECT a.animal_id, a.name, a.species, a.breed, a.age_months, a.sex, a.size, "
           "a.good_with_kids, a.image_url, a.status, s.name AS shelter, s.town "
           "FROM animals a JOIN shelters s ON a.shelter_id = s.shelter_id "
           "WHERE a.status <> 'adopted'")
    params = []

    #add a filter for species if the user picked one
    if species:
        sql += " AND a.species = %s"
        params.append(species)

    #add a filter for size if the user picked one
    if size:
        sql += " AND a.size = %s"
        params.append(size)

    sql += " ORDER BY a.date_listed DESC, a.name"

    #run the query against the PostgreSQL database
    results = query(sql, params)

    #if a user is signed in, find which animals they have already saved
    #so the page can show "Saved" instead of "Save" on those cards
    saved_ids = []
    if session.get('user_id'):
        saved = query("SELECT animal_id FROM favourites WHERE user_id = %s",
                      (session['user_id'],))
        saved_ids = [row['animal_id'] for row in saved]

    return render_template('animals.html', title='Browse Pets', animals=results,
                           species=species, size=size, saved_ids=saved_ids)

#create an association for the URL /enquiry
@app.route('/enquiry', methods=['GET', 'POST'])

#create the enquiry page - saves adoption enquiries to the database
def enquiry():
    #create an instance of an enquiryform obj and store in a variable called form
    form = EnquiryForm()

    #fill the animal drop-down with available animals from the database
    available = query("SELECT animal_id, name, breed FROM animals "
                      "WHERE status = 'available' ORDER BY name")
    form.animal.choices = [(a['animal_id'], a['name'] + ' (' + a['breed'] + ')') for a in available]

    if form.validate_on_submit():
        #check the email belongs to a registered user
        users = query("SELECT user_id, first_name FROM users WHERE email = %s",
                      (form.email.data.strip().lower(),))

        if not users:
            form.email.errors.append('No account found with that email.')
        else:
            #save the enquiry to the enquiries table
            execute("INSERT INTO enquiries (user_id, animal_id, message) VALUES (%s, %s, %s)",
                    (users[0]['user_id'], form.animal.data, form.message.data))
            flash('Thanks ' + users[0]['first_name'] + ', your enquiry has been sent to the shelter!')
            return redirect(url_for('enquiry'))

    #show the 10 most recent enquiries from the database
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

#create the favourites page - shows the animals the signed-in user has saved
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

#save an animal to the signed-in user's favourites
def add_favourite(animal_id):
    #ON CONFLICT DO NOTHING stops the same animal being saved twice
    #(the favourites table has a UNIQUE (user_id, animal_id) constraint)
    execute("INSERT INTO favourites (user_id, animal_id) VALUES (%s, %s) "
            "ON CONFLICT (user_id, animal_id) DO NOTHING",
            (session['user_id'], animal_id))
    flash('Added to your favourites.')
    #go back to the page the user was on, or the browse page
    return redirect(request.referrer or url_for('animals'))

#create an association for the URL /favourites/remove/<animal_id>
@app.route('/favourites/remove/<int:animal_id>', methods=['POST'])
@login_required

#remove an animal from the signed-in user's favourites
def remove_favourite(animal_id):
    execute("DELETE FROM favourites WHERE user_id = %s AND animal_id = %s",
            (session['user_id'], animal_id))
    flash('Removed from your favourites.')
    return redirect(request.referrer or url_for('favourites'))
