"""Static UI regression tests that also work in headless CI."""
from pathlib import Path
from unittest import TestCase
from version import VERSION


class FrontendTests(TestCase):
    def test_primary_actions_and_updater_are_visible(self):
        source=Path('app.py').read_text(encoding='utf-8')
        self.assertIn("self.update_button.pack(side='right')", source)
        self.assertIn("'Primary.TButton'", source)
        self.assertIn("'Action.TButton'", source)
        self.assertIn("self.controls.append(btn)", source)
        self.assertIn("self.console=tk.Text(", source)
        for action in ('self.remote','self.ranking_only','self.local_pdf','self.local_image'):
            self.assertIn(action, source)

    def test_classic_palette_and_resize(self):
        source=Path('app.py').read_text(encoding='utf-8')
        self.assertIn("NAVY = '#173747'", source)
        self.assertIn("self.root.minsize(840,700)", source)
        self.assertIn("VERARBEITUNGSPROTOKOLL", source)
        self.assertEqual(VERSION,'3.2.3')
