"""Finalize the Qt 3.2.6 release after all previous patches."""
from pathlib import Path

Path('version.py').write_text("VERSION='3.2.6'\n",encoding='utf-8')
legacy=Path('tests/test_v322_updater.py')
source=legacy.read_text(encoding='utf-8')
before='self.assertEqual(VERSION, "3.2.5")'
after='self.assertEqual(VERSION, "3.2.6")'
if source.count(before)!=1:
    raise RuntimeError(f'Legacy version assertion missing: {before}')
legacy.write_text(source.replace(before,after,1),encoding='utf-8')
app=Path('app_qt.py').read_text(encoding='utf-8')
for expected in ['class ToggleSwitch','self.dark_switch=ToggleSwitch','QMessageBox QLabel','self.year_minus=QPushButton','self.year_plus=QPushButton']:
    if expected not in app:
        raise RuntimeError('Qt 3.2.6 UI incomplete: '+expected)
print('Qt UI 3.2.6 verified: season buttons, dark-mode switch, readable dialogs')
