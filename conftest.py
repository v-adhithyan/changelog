from unittest.mock import patch

import pytest


@pytest.fixture(autouse=True)
def stub_account_provisioning():
    with patch('v1.accounts.signals.requests') as requests, patch('v1.accounts.signals.send_to_slack'):
        requests.post.return_value.ok = True
        yield
