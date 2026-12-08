import allure
import pytest

pytestmark = [
    pytest.mark.api,
    pytest.mark.smoke,
    allure.epic("JSONPlaceholder API"),
    allure.feature("文章 Posts"),
    allure.severity(allure.severity_level.NORMAL),
]
@allure.title("获取文章 {post_id} 的字段")
@pytest.mark.parametrize("post_id", [1, 2, 100])
def test_get_post_returns_expected_fields(api, base_url, post_id):
    resp = api.get(f"{base_url}/posts/{post_id}", timeout=10)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == post_id
    assert isinstance(data["userId"], int)
    assert data["title"]
def test_get_missing_post_returns_404(api, base_url):
    resp = api.get(f"{base_url}/posts/999999", timeout=10)
    assert resp.status_code == 404
def test_filter_posts_by_user_returns_only_that_user(api, base_url):
    resp = api.get(f"{base_url}/posts", params={"userId": 1}, timeout=10)
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 10
    assert all(item["userId"] == 1 for item in items)
def test_get_user_returns_expected_fields(api, base_url):
    resp = api.get(f"{base_url}/users/1", timeout=10)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert "@" in data["email"]
def test_list_posts_returns_100_items(api, base_url):
    resp = api.get(f"{base_url}/posts", timeout=10)
    assert resp.status_code == 200
    assert len(resp.json()) == 100
