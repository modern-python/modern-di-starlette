import sys
import sysconfig
import typing

import modern_di
import pytest
from starlette.applications import Starlette
from starlette.testclient import TestClient

import modern_di_starlette
from tests.dependencies import Dependencies


@pytest.fixture
def app() -> Starlette:
    app_ = Starlette()
    container = modern_di.Container(groups=[Dependencies])
    modern_di_starlette.setup_di(app_, container=container)
    return app_


@pytest.fixture
def client(app: Starlette) -> typing.Iterator[TestClient]:
    with TestClient(app=app) as test_client:
        yield test_client


@pytest.fixture(scope="session", autouse=True)
def _check_gil_after_tests() -> typing.Iterator[None]:
    yield
    assert (
        sys.version_info < (3, 13) or not sysconfig.get_config_var("Py_GIL_DISABLED") or not sys._is_gil_enabled()  # noqa: SLF001
    ), "GIL was enabled during the test session"
