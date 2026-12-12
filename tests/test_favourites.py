#test_favourites.py
#Tests for Feature 4 - Favourites


#fake favourite
def fake_favourite():
    return [{'animal_id': 1, 'name': 'Bella', 'breed': 'Labrador cross',
             'age_months': 24, 'size': 'large', 'image_url': '🐕',
             'status': 'available', 'shelter': 'Riverside Animal Rescue',
             'town': 'Ballincollig', 'saved': '12 Dec 2026'}]


#test logged-out users go to login
def test_favourites_requires_login(client, fake_db):
    response = client.get('/favourites')
    assert response.status_code == 302
    assert '/login' in response.headers['Location']


#test the favourites page
def test_favourites_page_lists_saved(logged_in_client, fake_db):
    fake_db.results['FROM favourites f'] = fake_favourite()
    response = logged_in_client.get('/favourites')
    assert response.status_code == 200
    assert b'My Favourites' in response.data
    assert b'Bella' in response.data
    assert b'1 saved pet(s)' in response.data


#test the empty message shows when nothing is saved
def test_favourites_page_empty(logged_in_client, fake_db):
    response = logged_in_client.get('/favourites')
    assert b"You haven't saved any pets yet." in response.data


#test saving an animal
def test_add_favourite(logged_in_client, fake_db):
    response = logged_in_client.post('/favourites/add/5', follow_redirects=True)
    assert response.status_code == 200
    assert b'Added to your favourites.' in response.data
    sql, params = fake_db.executed[0]
    assert 'INSERT INTO favourites' in sql
    assert params == (1, 5)


#test saving needs login
def test_add_favourite_requires_login(client, fake_db):
    response = client.post('/favourites/add/5')
    assert response.status_code == 302
    assert fake_db.executed == []


#test removing an animal
def test_remove_favourite(logged_in_client, fake_db):
    response = logged_in_client.post('/favourites/remove/5', follow_redirects=True)
    assert b'Removed from your favourites.' in response.data
    sql, params = fake_db.executed[0]
    assert 'DELETE FROM favourites' in sql
    assert params == (1, 5)


#test add/remove only allow POST
def test_add_favourite_get_not_allowed(logged_in_client, fake_db):
    response = logged_in_client.get('/favourites/add/5')
    assert response.status_code == 405


#test save buttons when logged in
def test_browse_shows_save_button_when_logged_in(logged_in_client, fake_db):
    fake_db.results['FROM animals a'] = [{'animal_id': 2, 'name': 'Oscar', 'species': 'cat',
                                          'breed': 'Domestic shorthair', 'age_months': 48,
                                          'sex': 'male', 'size': 'small', 'good_with_kids': False,
                                          'image_url': '🐈', 'status': 'available',
                                          'shelter': 'Lee City Animal Welfare', 'town': 'Cork City'}]
    fake_db.results['FROM favourites WHERE'] = []
    response = logged_in_client.get('/animals')
    assert 'Save to favourites'.encode() in response.data
