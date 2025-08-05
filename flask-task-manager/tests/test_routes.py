import pytest
from app import create_app, db
from app.models import Task

@pytest.fixture
def client():
    app = create_app()
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.test_client() as client:
        with app.app_context():
            db.create_all()
        yield client


def test_create_task(client):
    response = client.post('/tasks', json={'title': 'Test task'})
    assert response.status_code == 201
    assert response.json['title'] == 'Test task'
    assert response.json['completed'] is False


def test_get_tasks(client):
    client.post('/tasks', json={'title': 'Task 1'})
    client.post('/tasks', json={'title': 'Task 2'})
    response = client.get('/tasks')
    assert response.status_code == 200
    assert len(response.json) == 2


def test_update_task(client):
    res = client.post('/tasks', json={'title': 'Old title'})
    task_id = res.json['id']
    response = client.put(f'/tasks/{task_id}', json={'title': 'New title', 'completed': True})
    assert response.status_code == 200
    assert response.json['title'] == 'New title'
    assert response.json['completed'] is True


def test_delete_task(client):
    res = client.post('/tasks', json={'title': 'To delete'})
    task_id = res.json['id']
    response = client.delete(f'/tasks/{task_id}')
    assert response.status_code == 200
    assert response.json['message'] == 'Task deleted'
