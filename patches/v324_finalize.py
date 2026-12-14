"""Version the Qt interface build after v323 patch is applied."""
from pathlib import Path

version = Path('version.py')
version.write_text("VERSION='3.2.4'\n", encoding='utf-8')

legacy_test = Path('tests/test_v322_updater.py')
if legacy_test.exists():
    source = legacy_test.read_text(encoding='utf-8')
    if 'self.assertEqual(VERSION, "3.2.3")' not in source:
        raise RuntimeError('Expected v3.2.3 updater test assertion not found')
    source = source.replace('self.assertEqual(VERSION, "3.2.3")',
                            'self.assertEqual(VERSION, "3.2.4")')
    legacy_test.write_text(source, encoding='utf-8')

if not Path('app_qt.py').is_file():
    raise RuntimeError('Qt GUI entry point app_qt.py missing from repository')
print('Korsar Qt desktop build v3.2.4 prepared')
