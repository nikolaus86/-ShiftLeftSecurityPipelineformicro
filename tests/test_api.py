"""
Тесты для API
"""
import pytest
from app.main import create_app

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

def test_health_check(client):
    """Тест эндпоинта /health"""
    response = client.get('/api/v1/health')
    assert response.status_code == 200
    data = response.get_json()
    assert data['status'] == 'healthy'

def test_get_data(client):
    """Тест эндпоинта /data"""
    response = client.get('/api/v1/data')
    assert response.status_code == 200
    data = response.get_json()
    assert 'items' in data
    assert isinstance(data['items'], list)

def test_echo_endpoint(client):
    """Тест эндпоинта /echo"""
    response = client.post('/api/v1/echo', 
                          json={'name': 'Test User'})
    assert response.status_code == 200
    assert 'Test User' in response.get_data(as_text=True)