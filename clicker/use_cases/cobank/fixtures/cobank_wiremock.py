import pytest
from qa_wiremock.scripts.teardown import run as teardown
from qa_wiremock.scripts.presetup import run as presetup
from qa_wiremock.wiremock_manager import WiremockManager

@pytest.fixture()
def clean():
    teardown()