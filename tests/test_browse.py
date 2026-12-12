#test_browse.py
#Tests for Feature 1 - Browse Pets (route: animals)


#a fake animal row as it would come back from the database
def fake_animals():
    return [{'animal_id': 1, 'name': 'Bella', 'species': 'dog', 'breed': 'Labrador cross',
             'age_months': 24, 'sex': 'female', 'size': 'large', 'good_with_kids': True,
             'image_url': '🐕', 'status': 'available',
             'shelter': 'Riverside Animal Rescue', 'town': 'Ballincollig'}]


#test the browse page loads and lists the animals from the database
def test_browse_lists_animals(client, fake_db):
    fake_db.results['FROM animals a'] = fake_animals()
    response = client.get('/animals')
    assert response.status_code == 200
    assert b'Bella' in response.data
    assert b'1 animal(s) found' in response.data


#test the filters are passed to the SQL query as parameters (not pasted into the SQL)
def test_browse_filters(client, fake_db, monkeypatch):
    from app import routes
    captured = {}

    def capture_query(sql, params=None):
        captured['sql'] = sql
        captured['params'] = params
        return []

    monkeypatch.setattr(routes, 'query', capture_query)
    client.get('/animals?species=dog&size=large')
    assert 'a.species = %s' in captured['sql']
    assert 'a.size = %s' in captured['sql']
    assert captured['params'] == ['dog', 'large']


#test the empty message shows when no animals match
def test_browse_no_results(client, fake_db):
    response = client.get('/animals?species=rabbit')
    assert b'No animals match those filters.' in response.data


#test the save buttons are hidden from visitors who are not signed in
def test_browse_hides_save_button_when_logged_out(client, fake_db):
    fake_db.results['FROM animals a'] = fake_animals()
    response = client.get('/animals')
    assert b'Save to favourites' not in response.data
