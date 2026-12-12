#test_browse.py
#Tests for Feature 1 - Browse Pets (route: animals)


#fake animal
def fake_animals():
    return [{'animal_id': 1, 'name': 'Bella', 'species': 'dog', 'breed': 'Labrador cross',
             'age_months': 24, 'sex': 'female', 'size': 'large', 'good_with_kids': True,
             'image_url': '🐕', 'status': 'available',
             'shelter': 'Riverside Animal Rescue', 'town': 'Ballincollig'}]


#test the browse page loads
def test_browse_lists_animals(client, fake_db):
    fake_db.results['FROM animals a'] = fake_animals()
    response = client.get('/animals')
    assert response.status_code == 200
    assert b'Bella' in response.data
    assert b'1 animal(s) found' in response.data


#test the filters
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


#test no save buttons when logged out
def test_browse_hides_save_button_when_logged_out(client, fake_db):
    fake_db.results['FROM animals a'] = fake_animals()
    response = client.get('/animals')
    assert b'Save to favourites' not in response.data
