import allure
import pytest

pytestmark = [
    pytest.mark.api,
    pytest.mark.smoke,
    allure.epic("JSONPlaceholder API"),
    allure.feature("用户 Users"),
    allure.severity(allure.severity_level.MINOR),
]


# Searching for a non-existent user returns 404
def test_get_missing_user_returns_404(api, base_url):
    response = api.get(f"{base_url}/users/1000", timeout=5)
    assert response.status_code == 404