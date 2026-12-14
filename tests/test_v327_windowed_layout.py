"""Responsive settings panel regression tests at windowed and maximized sizes.

Geometric checks work under Qt's Windows Fusion style and system scaling,
without needing a person to spot the overlap in a screenshot.
"""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PySide6.QtCore import QPoint, Qt
from PySide6.QtWidgets import QApplication, QLabel

import app_qt


class WindowedLayoutTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication(["korsar-responsive-ui-test"])
        cls.app.setStyle("Fusion")

    def test_controls_have_distinct_vertical_positions_in_small_window(self):
        for theme in (False,True):
            with self.subTest(dark_mode=theme),TemporaryDirectory() as tmp:
                with patch.object(app_qt.backend,"CONFIG_PATH",Path(tmp)/"settings.json"), \
                     patch.object(app_qt.backend,"load_settings",
                                  return_value={"folder":tmp,"show_browser":False,"dark_mode":theme}):
                    win=app_qt.KorsarWindow()
                    win.timer.stop()
                    win.setMinimumSize(870,690)
                    win.resize(870,690)
                    win.show()
                    self.app.processEvents()
                    scroll=win.settings_scroll
                    self.assertTrue(scroll.widgetResizable())
                    self.assertEqual(scroll.horizontalScrollBarPolicy(),Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
                    self.assertGreater(scroll.verticalScrollBar().maximum(),0,
                        "At minimum window size, lower settings should be scrollable.")

                    # All these controls share the settings scroll-content widget
                    # (or its row layouts). Their unscrolled positions must not overlap.
                    widgets=[win.year,win.folder,win.folder_choose,win.browser,win.dark_switch]
                    positions=[w.mapTo(win.settings_body,QPoint(0,0)).y() for w in widgets]
                    for current,next_item in zip(widgets,widgets[1:]):
                        top=current.mapTo(win.settings_body,QPoint(0,0)).y()
                        bottom=next_item.mapTo(win.settings_body,QPoint(0,0)).y()
                        self.assertGreaterEqual(bottom,top+current.height(),
                             f"Overlapping settings: {current.objectName()} / {next_item.objectName()}")

                    # Scroll to the bottom and confirm dark mode is really accessible,
                    # not drawn underneath a neighboring widget.
                    scrollbar=scroll.verticalScrollBar()
                    scrollbar.setValue(scrollbar.maximum())
                    self.app.processEvents()
                    top_left=win.dark_switch.mapTo(scroll.viewport(),QPoint(0,0))
                    self.assertGreater(top_left.y()+win.dark_switch.height(),0)
                    self.assertLess(top_left.y(),scroll.viewport().height())
                    win.close()
                    self.app.processEvents()

    def test_controls_stay_accessible_in_wide_window(self):
        with TemporaryDirectory() as tmp:
            with patch.object(app_qt.backend,"CONFIG_PATH",Path(tmp)/"settings.json"), \
                 patch.object(app_qt.backend,"load_settings",return_value={
                    "folder":tmp,"show_browser":False,"dark_mode":False
                 }):
                win=app_qt.KorsarWindow()
                win.timer.stop()
                win.resize(1300,950)
                win.show()
                self.app.processEvents()
                self.assertGreater(win.settings_scroll.viewport().width(),200)
                self.assertTrue(win.folder_choose.isEnabled())
                self.assertTrue(win.dark_switch.isEnabled())
                win.close()
