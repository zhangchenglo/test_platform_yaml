"""
Pytest 配置
"""
import pytest
import allure


@pytest.fixture(scope="session")
def http_client():
    """HTTP 客户端 fixture"""
    from framework.http_client import HttpClient
    client = HttpClient()
    yield client
    client.close()


def pytest_configure(config):
    """Pytest 配置"""
    config.addinivalue_line("markers", "smoke: 冒烟测试")
    config.addinivalue_line("markers", "regression: 回归测试")


@pytest.hookimpl(tryfirst=True, hookwrapper=True)
def pytest_runtest_makereport(item, call):
    """在测试报告中添加额外信息"""
    outcome = yield
    report = outcome.get_result()

    # 在测试失败时添加更多详情
    if report.when == "call" and report.failed:
        # 可以在这里添加截图等信息
        pass