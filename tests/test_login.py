#test_login.py
#Tests for Feature 3 - User Login (routes: login and logout)

from werkzeug.security import generate_password_hash


#a fake user row as it would come back from the users table
def fake_user():
    return [{'user_id': 1, 'first_name': 'Maeve',
             'password_hash': generate_password_hash('Password123!')}]


#test the login page loads and shows the form
def test_login_page_loads(client, fake_db):
    response = client.get('/login')
    assert response.status_code == 200
    assert b'Sign In' in response.data


#test a correct email and password signs the user in
def test_login_success(client, fake_db):
    fake_db.results['FROM users'] = fake_user()
    response = client.post('/login', data={'email': 'maeve.fitzgerald@example.com',
                                           'password': 'Password123!'},
                           follow_redirects=True)
    assert response.status_code == 200
    assert b'Welcome back, Maeve!' in response.data
    #the navigation bar should now show Logout instead of Login
    assert b'Logout (Maeve)' in response.data
    with client.session_transaction() as sess:
        assert sess['user_id'] == 1


#test a wrong password is rejected
def test_login_wrong_password(client, fake_db):
    fake_db.results['FROM users'] = fake_user()
    response = client.post('/login', data={'email': 'maeve.fitzgerald@example.com',
                                           'password': 'wrong'},
                           follow_redirects=True)
    assert b'Invalid email or password.' in response.data
    with client.session_transaction() as sess:
        assert 'user_id' not in sess


#test an email that is not in the database is rejected
def test_login_unknown_email(client, fake_db):
    response = client.post('/login', data={'email': 'nobody@example.com',
                                           'password': 'Password123!'},
                           follow_redirects=True)
    assert b'Invalid email or password.' in response.data


#test empty fields show validation errors
def test_login_requires_fields(client, fake_db):
    response = client.post('/login', data={'email': '', 'password': ''})
    assert response.status_code == 200
    assert b'This field is required.' in response.data


#test logout clears the session
def test_logout(logged_in_client, fake_db):
    response = logged_in_client.get('/logout', follow_redirects=True)
    assert b'You have been signed out.' in response.data
    with logged_in_client.session_transaction() as sess:
        assert 'user_id' not in sess
