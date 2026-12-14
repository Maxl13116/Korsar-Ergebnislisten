"""Finalize the 3.2.7 responsive Windows UI release after the 3.2.6 patches.

This applies only to release metadata; the revised Qt UI is kept outside
the original 3.2.0 archive, as in previous versions.
"""
from pathlib import Path

Path("version.py").write_text("VERSION='3.2.7'\n", encoding="utf-8")
legacy=Path("tests/test_v322_updater.py")
s=legacy.read_text(encoding="utf-8")
before='self.assertEqual(VERSION, "3.2.6")'
assert s.count(before)==1, "Version assertion not found in prior tests"
legacy.write_text(s.replace(before,'self.assertEqual(VERSION, "3.2.7")'),encoding="utf-8")
qt=Path("app_qt.py").read_text(encoding="utf-8")
for expected in ("self.settings_scroll=QScrollArea(right)",
                 "settings_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)",
                 "self.settings_body.setMinimumHeight",
                 "QScrollArea#SettingsScroll"):
    assert expected in qt, f"Responsive UI patch missing: {expected}"
print("Responsive Qt UI and release metadata v3.2.7 ready")
