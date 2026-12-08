import allure
import pytest

pytestmark = [
    pytest.mark.api,
    pytest.mark.smoke,
    allure.epic("JSONPlaceholder API"),
    allure.feature("评论 Comments"),
    allure.severity(allure.severity_level.NORMAL),
]


def test_get_comments_for_post_returns_only_that_post(api, base_url):
    resp = api.get(f"{base_url}/posts/1/comments", timeout=10)
    assert resp.status_code == 200
    items = resp.json()
    assert len(items) == 5
    assert all(item["postId"] == 1 for item in items)
    assert all("@" in item["email"] for item in items)


def test_get_comment_returns_expected_fields(api, base_url):
    resp = api.get(f"{base_url}/comments/1", timeout=10)
    assert resp.status_code == 200
    data = resp.json()
    assert data["id"] == 1
    assert data["postId"] == 1
    assert data["name"]
    assert data["body"]


@allure.title("文章 {post_id} 应有 5 条评论")
@pytest.mark.parametrize("post_id", [1, 50, 100])
def test_each_post_has_five_comments(api, base_url, post_id):
    resp = api.get(f"{base_url}/posts/{post_id}/comments", timeout=10)
    assert resp.status_code == 200
    assert len(resp.json()) == 5
