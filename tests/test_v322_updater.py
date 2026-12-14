"""Regression checks for the visible update control and private-release fallback."""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch
from urllib.error import HTTPError

from update_manager import check_for_update, PrivateRepositoryError, RELEASES_URL
from version import VERSION


class UpdaterTests(TestCase):
    def test_releases_are_handled_without_token_in_private_repo(self):
        with patch("update_manager._get", side_effect=HTTPError("https://api.github.com",404,"Not Found",{},None)):
            with self.assertRaises(PrivateRepositoryError):
                check_for_update(VERSION)
        self.assertIn("github.com/Maxl13116/Korsar-Ergebnislisten/releases", RELEASES_URL)

    def test_update_button_is_in_visible_top_row(self):
        app=Path("app.py").read_text(encoding="utf-8")
        self.assertIn("self.update_button.pack(side='right')", app)
        self.assertIn("self.update_button=ttk.Button(row,", app)
        self.assertNotIn("ttk.Button(bottom,text='Updates prüfen'", app)

    def test_version_bumped(self):
        self.assertEqual(VERSION, "3.2.2")
