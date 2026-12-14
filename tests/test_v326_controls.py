"""Regression checks for accessible season controls and light/dark dialogs."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtWidgets import QApplication, QAbstractSpinBox, QMessageBox
import app_qt


class ControlsTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication(['korsar-controls-test'])
        cls.app.setStyle('Fusion')

    def test_controls_theme_and_dialogs(self):
        with TemporaryDirectory() as temp:
            config=Path(temp)/'settings.json'
            with patch.object(app_qt.backend,'CONFIG_PATH',config), patch.object(
                app_qt.backend,'load_settings',return_value={'folder':temp,'show_browser':False,'dark_mode':False}
            ):
                win=app_qt.KorsarWindow();win.timer.stop()
                try:
                    self.assertEqual(win.year.buttonSymbols(),QAbstractSpinBox.ButtonSymbols.NoButtons)
                    self.assertEqual(win.year_minus.text(),'−')
                    self.assertEqual(win.year_plus.text(),'+')
                    year=win.year.value()
                    win.year_plus.click();self.assertEqual(win.year.value(),year+1)
                    win.year_minus.click();self.assertEqual(win.year.value(),year)
                    self.assertFalse(win.browser.isChecked())
                    self.assertFalse(win.dark_switch.isChecked())
                    self.assertTrue(win.findChild(app_qt.QPushButton,'FolderButton'))
                    self.assertIn('QMessageBox QLabel',app_qt.STYLESHEET)
                    self.assertIn('QMessageBox QLabel',app_qt.DARK_STYLESHEET)
                    self.assertIn('QFileDialog QTreeView',app_qt.DARK_STYLESHEET)
                    box=QMessageBox(win);box.setText('Lesbarer Dialog in beiden Modi')
                    win.dark_switch.click()
                    self.assertEqual(self.app.styleSheet(),app_qt.DARK_STYLESHEET)
                    self.assertTrue(box.styleSheet() in ('',app_qt.DARK_STYLESHEET))
                    win.browser.click()
                    data=json.loads(config.read_text(encoding='utf-8'))
                    self.assertTrue(data['dark_mode'])
                    self.assertTrue(data['show_browser'])
                    self.assertEqual(data['folder'],temp)
                    win.dark_switch.click()
                    self.assertEqual(self.app.styleSheet(),app_qt.STYLESHEET)
                finally:win.close()

    def test_dark_mode_preference_is_loaded(self):
        with TemporaryDirectory() as temp:
            with patch.object(app_qt.backend,'CONFIG_PATH',Path(temp)/'settings.json'), patch.object(
                app_qt.backend,'load_settings',return_value={'folder':temp,'show_browser':True,'dark_mode':True}
            ):
                win=app_qt.KorsarWindow();win.timer.stop()
                try:
                    self.assertTrue(win.dark_switch.isChecked())
                    self.assertTrue(win.browser.isChecked())
                    self.assertEqual(self.app.styleSheet(),app_qt.DARK_STYLESHEET)
                finally:win.close()
