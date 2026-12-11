from fastapi.testclient import TestClient
from src.sentinel.api import app

client=TestClient(app)


def test_health():
    assert client.get('/health').json()['synthetic'] is True


def test_invalid_score_is_rejected_before_model_load():
    assert client.post('/score',json={'amount':-1}).status_code==422


def test_pagination_is_bounded():
    assert client.get('/transactions?limit=10001').status_code==422


def test_case_state_contract():
    payload={'expected_version':1,'status':'closed','decision':'unresolved','reason':'test'}
    assert client.patch('/cases/unknown',json=payload).status_code==422
