#test_enquiry.py
#Tests for Feature 2 - Adoption Enquiry (route: enquiry)


#set up the fake database with one available animal and one registered user
def setup_db(fake_db, user_exists=True):
    fake_db.results['FROM animals WHERE status'] = [
        {'animal_id': 1, 'name': 'Bella', 'breed': 'Labrador cross'}]
    if user_exists:
        fake_db.results['FROM users WHERE email'] = [{'user_id': 1, 'first_name': 'Maeve'}]


#test the enquiry page loads with the animal drop-down filled in
def test_enquiry_page_loads(client, fake_db):
    setup_db(fake_db)
    response = client.get('/enquiry')
    assert response.status_code == 200
    assert b'Adoption Enquiry' in response.data
    assert b'Bella (Labrador cross)' in response.data


#test a valid enquiry is saved to the enquiries table
def test_enquiry_saved(client, fake_db):
    setup_db(fake_db)
    response = client.post('/enquiry', data={'email': 'Maeve.Fitzgerald@example.com ',
                                             'animal': '1',
                                             'message': 'I would love to meet Bella.'},
                           follow_redirects=True)
    assert b'your enquiry has been sent to the shelter' in response.data
    sql, params = fake_db.executed[0]
    assert 'INSERT INTO enquiries' in sql
    assert params == (1, 1, 'I would love to meet Bella.')


#test an email with no account is rejected and nothing is saved
def test_enquiry_unknown_email(client, fake_db):
    setup_db(fake_db, user_exists=False)
    response = client.post('/enquiry', data={'email': 'nobody@example.com',
                                             'animal': '1', 'message': 'Hello'})
    assert b'No account found with that email.' in response.data
    assert fake_db.executed == []


#test a missing message is rejected
def test_enquiry_requires_message(client, fake_db):
    setup_db(fake_db)
    response = client.post('/enquiry', data={'email': 'maeve.fitzgerald@example.com',
                                             'animal': '1', 'message': ''})
    assert b'This field is required.' in response.data
    assert fake_db.executed == []
