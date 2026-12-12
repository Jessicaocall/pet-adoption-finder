#test_favourites.py
#Tests for Feature 4 - Favourites shortlist
#(routes: favourites, add_favourite and remove_favourite)


#a fake favourite row as it would come back from the database
def fake_favourite():
    return [{'animal_id': 1, 'name': 'Bella', 'breed': 'Labrador cross',
             'age_months': 24, 'size': 'large', 'image_url': '🐕',
             'status': 'available', 'shelter': 'Riverside Animal Rescue',
             'town': 'Ballincollig', 'saved': '12 Dec 2026'}]


#test visitors who are not signed in are sent to the login page
def test_favourites_requires_login(client, fake_db):
    response = client.get('/favourites')
    assert response.status_code == 302
    assert '/login' in response.headers['Location']


#test the favourites page lists the user's saved animals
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


#test saving an animal runs an INSERT for the signed-in user
def test_add_favourite(logged_in_client, fake_db):
    response = logged_in_client.post('/favourites/add/5', follow_redirects=True)
    assert response.status_code == 200
    assert b'Added to your favourites.' in response.data
    sql, params = fake_db.executed[0]
    assert 'INSERT INTO favourites' in sql
    assert params == (1, 5)


#test saving requires a signed-in user and changes nothing otherwise
def test_add_favourite_requires_login(client, fake_db):
    response = client.post('/favourites/add/5')
    assert response.status_code == 302
    assert fake_db.executed == []


#test removing an animal runs a DELETE for the signed-in user
def test_remove_favourite(logged_in_client, fake_db):
    response = logged_in_client.post('/favourites/remove/5', follow_redirects=True)
    assert b'Removed from your favourites.' in response.data
    sql, params = fake_db.executed[0]
    assert 'DELETE FROM favourites' in sql
    assert params == (1, 5)


#test the add/remove routes only accept POST (a link cannot change data)
def test_add_favourite_get_not_allowed(logged_in_client, fake_db):
    response = logged_in_client.get('/favourites/add/5')
    assert response.status_code == 405


#test the browse page shows the save buttons to signed-in users
def test_browse_shows_save_button_when_logged_in(logged_in_client, fake_db):
    fake_db.results['FROM animals a'] = [{'animal_id': 2, 'name': 'Oscar', 'species': 'cat',
                                          'breed': 'Domestic shorthair', 'age_months': 48,
                                          'sex': 'male', 'size': 'small', 'good_with_kids': False,
                                          'image_url': '🐈', 'status': 'available',
                                          'shelter': 'Lee City Animal Welfare', 'town': 'Cork City'}]
    fake_db.results['FROM favourites WHERE'] = []
    response = logged_in_client.get('/animals')
    assert 'Save to favourites'.encode() in response.data
