"""Visual refresh for the Korsar Tkinter desktop app, v3.2.3.

Presentation-only: PDF, website, ranking and Excel routines stay intact.
Requires the v3.2.2 toolbar updater patch to run first.
"""
from pathlib import Path


NEW_BUILD = '''    def _build(self):
        # Quiet nautical palette and native, rectangular Windows-like controls.
        BG = '#F2F5F6'
        CARD = '#FFFFFF'
        NAVY = '#173747'
        INK = '#1D3440'
        MUTED = '#647883'
        BORDER = '#D8E2E6'
        ACCENT = '#236D83'
        ACCENT_HOVER = '#1B6074'

        style = ttk.Style(self.root)
        try:
            style.theme_use('clam')
        except tk.TclError:
            pass
        style.configure('.', font=('Segoe UI', 10))
        style.configure('TFrame', background=BG)
        style.configure('Card.TFrame', background=CARD)
        style.configure('Card.TLabel', background=CARD, foreground=INK)
        style.configure('CardMuted.TLabel', background=CARD, foreground=MUTED)
        style.configure('Card.TCheckbutton', background=CARD, foreground=INK,
                        font=('Segoe UI', 10))
        style.map('Card.TCheckbutton', background=[('active', CARD)])
        style.configure('TButton', font=('Segoe UI', 10), padding=(12, 9),
                        background='#EAF1F4', foreground=INK,
                        bordercolor='#BFCFD6', borderwidth=1, relief='flat')
        style.map('TButton', background=[('active', '#EAF0F2'), ('pressed', '#DFE9ED')])
        style.configure('Primary.TButton', font=('Segoe UI', 10, 'bold'),
                        padding=(12, 12), background=ACCENT, foreground='#FFFFFF',
                        bordercolor=ACCENT, relief='flat')
        style.map('Primary.TButton',
                  background=[('disabled', '#A9BEC6'), ('pressed', '#154F62'),
                              ('active', ACCENT_HOVER)],
                  foreground=[('disabled', '#EEF2F4'), ('active', '#FFFFFF')])
        style.configure('Action.TButton', font=('Segoe UI', 10), padding=(12, 12),
                        background='#E7F0F3', foreground=INK,
                        bordercolor='#B9CED6', borderwidth=1, relief='flat')
        style.map('Action.TButton', background=[('active', '#E5F0F2'),
                                                 ('pressed', '#D6E8ED')])
        style.configure('Utility.TButton', font=('Segoe UI', 10), padding=(11, 6),
                        background='#ECF3F5', foreground=INK, bordercolor='#B5CAD2',
                        borderwidth=1, relief='flat')
        style.map('Utility.TButton', background=[('active', '#EDF3F5')])
        style.configure('TEntry', padding=(7, 6), fieldbackground='#FFFFFF',
                        bordercolor='#BACAD0')
        style.configure('Marine.Horizontal.TProgressbar',
                        background=ACCENT, troughcolor='#E1E9EB',
                        bordercolor='#E1E9EB', lightcolor=ACCENT,
                        darkcolor=ACCENT, thickness=6)
        style.configure('Treeview', background='#FFFFFF', fieldbackground='#FFFFFF',
                        foreground=INK, rowheight=27, font=('Segoe UI', 10))
        style.configure('Treeview.Heading', background='#E9F0F3', foreground=INK,
                        font=('Segoe UI', 10, 'bold'))

        self.root.configure(bg=BG)
        header = tk.Frame(self.root, bg=NAVY, padx=24, pady=16)
        header.pack(fill='x')
        title_area = tk.Frame(header, bg=NAVY)
        title_area.pack(side='left', anchor='w')
        tk.Label(title_area, text='KORSAR', background=NAVY, foreground='#83C3D0',
                 font=('Segoe UI', 10, 'bold'), anchor='w').pack(anchor='w')
        tk.Label(title_area, text='Ergebnislisten', background=NAVY,
                 foreground='#FFFFFF', font=('Segoe UI', 20, 'bold'),
                 anchor='w').pack(anchor='w', pady=(0, 3))
        tk.Label(title_area,
                 text='Regatta-Ergebnisse und Jahresrangliste · Excel-Export im DIN-A5-Format',
                 background=NAVY, foreground='#C5D8DF',
                 font=('Segoe UI', 9), anchor='w').pack(anchor='w')
        tk.Label(header, text='DESKTOP  /  v' + VERSION, background=NAVY,
                 foreground='#B7CED7', font=('Segoe UI', 9, 'bold'))\
            .pack(side='right', anchor='ne', pady=(3, 0))

        wrap = ttk.Frame(self.root, padding=(19, 14, 19, 12))
        wrap.pack(fill='both', expand=True)

        config_border = tk.Frame(wrap, bg=CARD,
                                 highlightbackground=BORDER, highlightthickness=1)
        config_border.pack(fill='x')
        config = ttk.Frame(config_border, style='Card.TFrame',
                           padding=(17, 12, 17, 14))
        config.pack(fill='x')

        ttk.Label(config, text='EINSTELLUNGEN', style='CardMuted.TLabel',
                  font=('Segoe UI', 9, 'bold')).pack(anchor='w', pady=(0, 7))
        row = ttk.Frame(config, style='Card.TFrame')
        row.pack(fill='x')
        ttk.Label(row, text='Jahr', style='Card.TLabel').pack(side='left')
        ttk.Entry(row, width=8, textvariable=self.year).pack(side='left', padx=(10, 22))
        ttk.Checkbutton(row, text='Browser beim Website-Abruf anzeigen',
                        variable=self.browser, style='Card.TCheckbutton').pack(side='left')
        self.update_button=ttk.Button(row, text='Updates prüfen',
                                      style='Utility.TButton',
                                      command=lambda:self.check_updates(silent=False))
        self.update_button.pack(side='right')

        ttk.Label(config, text='Zielordner für Excel-Dateien und Prüfprotokoll',
                  style='CardMuted.TLabel').pack(anchor='w', pady=(13, 5))
        folder = ttk.Frame(config, style='Card.TFrame')
        folder.pack(fill='x')
        ttk.Entry(folder, textvariable=self.folder).pack(side='left', fill='x', expand=True)
        ttk.Button(folder, text='Ordner wählen', style='Utility.TButton',
                   command=self.choose_folder).pack(side='left', padx=(9, 0))

        action_head = ttk.Frame(wrap)
        action_head.pack(fill='x', pady=(13, 7))
        ttk.Label(action_head, text='EXPORT & IMPORT', background=BG,
                  foreground=INK, font=('Segoe UI', 10, 'bold')).pack(side='left')
        ttk.Label(action_head, text='Gewünschte Verarbeitung starten',
                  background=BG, foreground=MUTED,
                  font=('Segoe UI', 9)).pack(side='right')

        actions = ttk.Frame(wrap)
        actions.pack(fill='x')
        actions.columnconfigure(0, weight=1, uniform='actions')
        actions.columnconfigure(1, weight=1, uniform='actions')
        self.controls = []
        for label, method, grid_row, grid_col, button_style in [
            ('Website verarbeiten  +  Jahresrangliste', self.remote, 0, 0,
             'Primary.TButton'),
            ('Nur Jahresrangliste exportieren', self.ranking_only, 0, 1,
             'Action.TButton'),
            ('PDF-Ergebnislisten importieren', self.local_pdf, 1, 0,
             'Action.TButton'),
            ('Screenshot / Bild importieren', self.local_image, 1, 1,
             'Action.TButton'),
        ]:
            btn=ttk.Button(actions, text=label, command=method, style=button_style)
            btn.grid(row=grid_row, column=grid_col, sticky='ew',
                     padx=(0, 5) if grid_col==0 else (5, 0),
                     pady=(0, 7) if grid_row==0 else (0, 0))
            self.controls.append(btn)

        self.progress = ttk.Progressbar(wrap, mode='indeterminate',
                                        style='Marine.Horizontal.TProgressbar')
        self.progress.pack(fill='x', pady=(14, 7))
        status_row = ttk.Frame(wrap)
        status_row.pack(fill='x')
        dot = tk.Canvas(status_row, width=12, height=12, bg=BG,
                        borderwidth=0, highlightthickness=0)
        dot.create_oval(2, 2, 10, 10, fill='#3A9878', outline='')
        dot.pack(side='left', padx=(0, 7))
        ttk.Label(status_row, textvariable=self.status, background=BG,
                  foreground=ACCENT, font=('Segoe UI', 10)).pack(side='left')

        log_head = ttk.Frame(wrap)
        log_head.pack(fill='x', pady=(16, 7))
        ttk.Label(log_head, text='VERARBEITUNGSPROTOKOLL', background=BG,
                  foreground=INK, font=('Segoe UI', 10, 'bold')).pack(side='left')
        ttk.Label(log_head, text='Fortschritt, Hinweise und Fehler',
                  background=BG, foreground=MUTED,
                  font=('Segoe UI', 9)).pack(side='right')

        footer = ttk.Frame(wrap)
        footer.pack(side='bottom', fill='x', pady=(10, 0))
        ttk.Button(footer, text='Zielordner öffnen',
                   style='Utility.TButton', command=self.open_folder).pack(side='left')
        ttk.Label(footer, text='Ausgabe lokal  ·  Prüfpflichtige Listen im CSV-Protokoll',
                  background=BG, foreground=MUTED,
                  font=('Segoe UI', 9)).pack(side='right')

        log_border = tk.Frame(wrap, bg=CARD, highlightbackground=BORDER,
                              highlightthickness=1)
        log_border.pack(fill='both', expand=True)
        log_frame = tk.Frame(log_border, bg=CARD, padx=2, pady=2)
        log_frame.pack(fill='both', expand=True)
        self.console=tk.Text(log_frame, wrap='word', font=('Consolas', 10),
                             background='#FCFDFD', foreground='#31434D',
                             relief='flat', borderwidth=0, padx=10, pady=9,
                             insertbackground=INK, selectbackground='#C4E1E9')
        self.console.pack(side='left', fill='both', expand=True)
        scrollbar=ttk.Scrollbar(log_frame, orient='vertical',
                                command=self.console.yview)
        scrollbar.pack(side='right', fill='y')
        self.console.config(yscrollcommand=scrollbar.set)
        self.log('Bereit: PDF-Dateien, Bilder oder Jahresübersicht auswählen.')

'''


def patch():
    p=Path('app.py')
    s=p.read_text(encoding='utf-8')
    start=s.index('    def _build(self):\n')
    end=s.index('    def choose_folder(self):\n',start)
    assert 'self.update_button' in s[start:end], 'Apply the v3.2.2 update patch first'
    s=s[:start]+NEW_BUILD+s[end:]
    old="self.root.geometry('1030x710');self.root.minsize(830,620)"
    assert s.count(old)==1, 'Expected legacy root size'
    s=s.replace(old,"self.root.geometry('1080x755');self.root.minsize(840,700)")
    p.write_text(s,encoding='utf-8')
    # The v3.2.2 regression suite checks that the updater version matches.
    test=Path('tests/test_v322_updater.py')
    if test.is_file():
        t=test.read_text(encoding='utf-8')
        if 'self.assertEqual(VERSION, "3.2.2")' in t:
            test.write_text(t.replace('self.assertEqual(VERSION, "3.2.2")',
                                      'self.assertEqual(VERSION, "3.2.3")'), encoding='utf-8')
    Path('version.py').write_text("VERSION='3.2.3'\n",encoding='utf-8')
    print('Korsar v3.2.3: classic desktop UI, primary action and top-row updater.')


if __name__=='__main__':
    patch()
