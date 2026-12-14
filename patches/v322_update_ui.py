"""Patch the v3.2.0 ZIP sources for the v3.2.2 update UI release.

The existing PDF and Excel parsers remain unchanged.
"""
from pathlib import Path


def replace_once(source, old, new, path):
    count=source.count(old)
    if count!=1:
        raise RuntimeError(f'{path}: expected one matching block, found {count}: {old[:85]!r}')
    return source.replace(old,new,1)


def patch():
    path='app.py'
    p=Path(path);s=p.read_text(encoding='utf-8')
    s=replace_once(s,
        'import threading\nimport tkinter as tk',
        'import threading\nimport webbrowser\nimport tkinter as tk',path)
    s=replace_once(s,
        'from update_manager import check_for_update, download_verified_update, run_installer',
        'from update_manager import check_for_update, download_verified_update, run_installer, PrivateRepositoryError, RELEASES_URL',path)
    s=replace_once(s,
        "        ttk.Checkbutton(row,text='Browser beim Website-Abruf anzeigen',variable=self.browser).pack(side='left')",
        "        ttk.Checkbutton(row,text='Browser beim Website-Abruf anzeigen',variable=self.browser).pack(side='left')\n"
        "        self.update_button=ttk.Button(row,text='Updates prüfen',command=lambda:self.check_updates(silent=False))\n"
        "        self.update_button.pack(side='right')\n"
        "        ttk.Label(row,text='Version '+VERSION,foreground='#607487').pack(side='right',padx=(0,12))",path)
    s=replace_once(s,
        "        ttk.Button(bottom,text='Updates prüfen',command=lambda:self.check_updates(silent=False)).pack(side='left',padx=(12,0))\n",
        '',path)
    s=replace_once(s,
        "            try:self.queue.put(('update_check',check_for_update(VERSION),silent))\n"
        "            except Exception as exc:self.queue.put(('update_check_error',str(exc),silent))",
        "            try:self.queue.put(('update_check',check_for_update(VERSION),silent))\n"
        "            except PrivateRepositoryError:self.queue.put(('update_private',silent))\n"
        "            except Exception as exc:self.queue.put(('update_check_error',str(exc),silent))",path)
    s=replace_once(s,
        "                elif kind=='update_check_error':\n",
        "                elif kind=='update_private':\n"
        "                    _,silent=msg\n"
        "                    if not silent:\n"
        "                        if messagebox.askyesno('Updates über GitHub',\n"
        "                            'Das Projekt ist aktuell privat. GitHub erlaubt deshalb keinen automatischen Download ohne Anmeldung.\\n\\n'\n"
        "                            'Ich kann die Releases-Seite in deinem Browser öffnen. Dort kannst du die neueste Setup-EXE herunterladen. '\n"
        "                            'Beim Installieren bleiben deine Einstellungen erhalten.\\n\\n'\n"
        "                            'GitHub-Releases jetzt öffnen?'):\n"
        "                            webbrowser.open(RELEASES_URL)\n"
        "                elif kind=='update_check_error':\n",path)
    p.write_text(s,encoding='utf-8')

    path='update_manager.py'
    p=Path(path);s=p.read_text(encoding='utf-8')
    s=replace_once(s,
        'import tempfile\nfrom urllib.parse import urlsplit',
        'import tempfile\nfrom urllib.error import HTTPError\nfrom urllib.parse import urlsplit',path)
    s=replace_once(s,
        "API = f'https://api.github.com/repos/{OWNER}/{REPO}/releases/latest'\n",
        "API = f'https://api.github.com/repos/{OWNER}/{REPO}/releases/latest'\n"
        "RELEASES_URL = f'https://github.com/{OWNER}/{REPO}/releases'\n\n"
        "class PrivateRepositoryError(RuntimeError):\n"
        "    \"\"\"GitHub returns 404 for private releases without an access token.\"\"\"\n\n",path)
    s=replace_once(s,
        '    data = json.loads(_get(API, 700_000))',
        "    try:\n"
        "        data = json.loads(_get(API, 700_000))\n"
        "    except HTTPError as exc:\n"
        "        if exc.code in (401, 403, 404):\n"
        "            raise PrivateRepositoryError('Privates Repository oder keine GitHub-Berechtigung') from exc\n"
        "        raise",path)
    p.write_text(s,encoding='utf-8')
    Path('version.py').write_text("VERSION='3.2.2'\n",encoding='utf-8')
    print('v3.2.2 update button on top, private repository handled.')


if __name__=='__main__':
    patch()
