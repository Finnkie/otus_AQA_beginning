import allure
import pytest


@pytest.hookimpl(wrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    """После падения теста прикрепляем скриншот страницы к отчёту Allure."""
    report = yield
    if report.when == "call" and report.failed:
        page = item.funcargs.get("page")
        if page is not None:
            allure.attach(
                page.screenshot(full_page=True),
                name="screenshot on failure",
                attachment_type=allure.attachment_type.PNG,
            )
    return report
