"""Offline tests for the YAJA dashboard safety helpers."""
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from yaja_dashboard import server


class DashboardHelperTests(unittest.TestCase):
    def test_setup_requires_token_key_and_profile(self):
        values = {"YAJA_DASHBOARD_TOKEN": "x", "GEMINI_API_KEY": "y", "YAJA_PROFILE_MD": "z"}
        with patch.dict(os.environ, values, clear=True):
            self.assertTrue(server.ready()[0])
        values["GEMINI_API_KEY"] = ""
        with patch.dict(os.environ, values, clear=True):
            self.assertFalse(server.ready()[0])

    def test_auth_requires_bearer_token(self):
        class Fake:
            headers = {"Authorization": "Bearer secret"}
        with patch.dict(os.environ, {"YAJA_DASHBOARD_TOKEN": "secret"}, clear=True):
            self.assertTrue(server.Handler.authorized(Fake()))
        Fake.headers = {"Authorization": "secret"}
        with patch.dict(os.environ, {"YAJA_DASHBOARD_TOKEN": "secret"}, clear=True):
            self.assertFalse(server.Handler.authorized(Fake()))

    def test_tail_handles_missing_file(self):
        with tempfile.TemporaryDirectory() as directory:
            self.assertEqual(server.tail(Path(directory) / "missing.log"), "")

    def test_pid_alive_rejects_invalid_pid(self):
        self.assertFalse(server.pid_alive(-1))
        self.assertFalse(server.pid_alive("123"))

    def test_redacts_configured_secrets(self):
        values = {"GEMINI_API_KEY": "abc-secret", "YAJA_DASHBOARD_TOKEN": "dash-secret"}
        with patch.dict(os.environ, values, clear=True):
            self.assertEqual(server.redact("abc-secret dash-secret visible"),
                             "[redacted] [redacted] visible")


if __name__ == "__main__":
    unittest.main()
