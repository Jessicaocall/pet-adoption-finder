#test_pages.py
#Tests for the basic web service (routes: index and about)


#test the home page loads on both of its URLs
def test_index(client):
    for url in ['/', '/index']:
        response = client.get(url)
        assert response.status_code == 200
        assert b'Your ticket to a new best friend' in response.data


#test the home page shows the featured animals
def test_index_shows_animals(client):
    response = client.get('/')
    assert b'Bella' in response.data
    assert b'Pet Passport' in response.data


#test the about page loads
def test_about(client):
    response = client.get('/about')
    assert response.status_code == 200
    assert b'Our mission' in response.data


#test a page that does not exist returns 404
def test_unknown_page(client):
    response = client.get('/does-not-exist')
    assert response.status_code == 404
