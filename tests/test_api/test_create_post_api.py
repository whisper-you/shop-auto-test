import allure
import pytest

pytestmark = [
    pytest.mark.api,
    pytest.mark.smoke,
    allure.epic("JSONPlaceholder API"),
    allure.feature("创建文章"),
    allure.severity(allure.severity_level.NORMAL),
]


def test_create_post_returns_201_with_new_id(api, base_url):
    payload = {"title": "foo", "body": "bar", "userId": 1}
    resp = api.post(f"{base_url}/posts", json=payload, timeout=10)
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] == 101
    assert data["title"] == payload["title"]
    assert data["body"] == payload["body"]
    assert data["userId"] == payload["userId"]
