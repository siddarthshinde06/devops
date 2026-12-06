
import pytest
from app import app, db, Student


@pytest.fixture
def client():
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'

    with app.app_context():
        db.create_all()

        with app.test_client() as client:
            yield client

        db.session.remove()
        db.drop_all()


def test_home_page(client):
    response = client.get('/')
    assert response.status_code == 200


def test_add_student(client):
    response = client.post('/add', data={
        'name': 'Rahul',
        'roll_number': '101',
        'math': '90',
        'science': '85',
        'english': '80'
    }, follow_redirects=True)

    assert response.status_code == 200
    assert b'Rahul' in response.data


def test_health(client):
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json == {'status': 'ok'}


def test_invalid_marks(client):
    response = client.post('/add', data={
        'name': 'Rahul',
        'roll_number': '102',
        'math': '150',
        'science': '85',
        'english': '80'
    }, follow_redirects=True)

    assert b'Math must be between 0 and 100' in response.data


def test_duplicate_roll_number(client):
    client.post('/add', data={
        'name': 'Rahul',
        'roll_number': '101',
        'math': '90',
        'science': '85',
        'english': '80'
    })

    response = client.post('/add', data={
        'name': 'Amit',
        'roll_number': '101',
        'math': '70',
        'science': '75',
        'english': '80'
    }, follow_redirects=True)

    assert b'already exists' in response.data


def test_student_grade():
    student = Student(
        name='Rahul',
        roll_number='103',
        math=90,
        science=85,
        english=95
    )

    assert student.average == 90
    assert student.grade == 'A'
