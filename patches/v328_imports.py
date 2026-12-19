"""Build-time upgrade: add mixed drag/drop, screenshot grid parser, retain v3.2.7 UI."""
from pathlib import Path


def replace_one(src,old,new,path):
    n=src.count(old)
    if n!=1:raise RuntimeError(f'{path}: expected one occurrence, got {n}: {old[:110]!r}')
    return src.replace(old,new,1)


def patch():
    path='image_parser.py'
    p=Path(path);s=p.read_text(encoding='utf-8')
    s=replace_one(s,'    lines=_build_lines(_read_tsv(path))\n',
        "    from grid_image_parser import try_grid_image\n"
        "    grid=try_grid_image(path,override_title,read_tsv=_read_tsv,find_tesseract=_find_executable)\n"
        "    if grid is not None:return grid\n"
        "    lines=_build_lines(_read_tsv(path))\n",path)
    p.write_text(s,encoding='utf-8')

    path='app.py'
    p=Path(path);s=p.read_text(encoding='utf-8')
    s=replace_one(s,
        "            elif mode in ('pdf','image'):\n"
        "                for fp in files:\n"
        "                    src=Path(fp)\n"
        "                    if mode=='pdf':convert(src.stem,str(src),src.read_bytes(),'PDF')\n"
        "                    else:convert(src.stem,str(src),None,'Screenshot/OCR')",
        "            elif mode in ('pdf','image','mixed'):\n"
        "                image_ext={'.png','.jpg','.jpeg','.webp','.bmp','.tif','.tiff'}\n"
        "                for fp in files:\n"
        "                    src=Path(fp)\n"
        "                    ext=src.suffix.lower()\n"
        "                    if mode=='pdf' or (mode=='mixed' and ext=='.pdf'):\n"
        "                        convert(src.stem,str(src),src.read_bytes(),'PDF')\n"
        "                    elif mode=='image' or (mode=='mixed' and ext in image_ext):\n"
        "                        convert(src.stem,str(src),None,'Screenshot/OCR')\n"
        "                    else:\n"
        "                        bad+=1\n"
        "                        report(src.name,'Fehler','',mode,False,'Fehler',0,'','Dateityp nicht unterstützt',str(src))\n"
        "                        log('Dateityp nicht unterstützt: '+str(src))",path)
    p.write_text(s,encoding='utf-8')

    path='app_qt.py'
    p=Path(path);s=p.read_text(encoding='utf-8')
    s=replace_one(s,'import app as backend\n',
                     'import app as backend\nfrom dropzone import FileDropArea\n',path)
    s=replace_one(s,
        'QScrollArea#SettingsScroll, QWidget#SettingsBody { background: transparent; border: 0px; }',
        'QScrollArea#SettingsScroll, QWidget#SettingsBody, QScrollArea#ActionsScroll, QWidget#ActionsBody { background: transparent; border: 0px; }\n'
        'QFrame#DropArea { background: #f2f8fb; border: 1px dashed #89afbd; border-radius: 9px; }\n'
        'QFrame#DropArea[dragging="true"] { background: #e6f4f9; border: 2px solid #197493; }\n'
        'QLabel#DropHint { color: #35566a; font-size: 9pt; }',path)
    s=replace_one(s,
        'DARK_STYLESHEET = STYLESHEET + r"""',
        'DARK_STYLESHEET = STYLESHEET + r"""\n'
        'QFrame#DropArea { background: #263d4a; border: 1px dashed #4f859c; }\n'
        'QFrame#DropArea[dragging="true"] { background: #305063; border: 2px solid #86cada; }\n'
        'QLabel#DropHint { color: #d6e8f0; }',path)
    s=replace_one(s,
        '        left=panel();left.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Preferred)\n'
        '        work=QVBoxLayout(left);work.setContentsMargins(23,20,23,22);work.setSpacing(13)',
        '        left=panel();left.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Preferred)\n'
        '        left_outer=QVBoxLayout(left);left_outer.setContentsMargins(0,0,0,0)\n'
        '        self.actions_scroll=QScrollArea(left);self.actions_scroll.setObjectName("ActionsScroll")\n'
        '        self.actions_scroll.setFrameShape(QFrame.Shape.NoFrame)\n'
        '        self.actions_scroll.setWidgetResizable(True)\n'
        '        self.actions_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)\n'
        '        actions_body=QWidget();actions_body.setObjectName("ActionsBody")\n'
        '        work=QVBoxLayout(actions_body);work.setContentsMargins(23,20,23,22);work.setSpacing(13)\n'
        '        work.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)\n'
        '        self.actions_scroll.setWidget(actions_body);left_outer.addWidget(self.actions_scroll)',path)
    s=replace_one(s,
        '        work.addStretch(1)\n        columns.addWidget(left,5)',
        '        self.drop_zone=FileDropArea()\n'
        '        self.drop_zone.filesDropped.connect(self.receive_files)\n'
        '        work.addWidget(self.drop_zone)\n'
        '        work.addStretch(1)\n'
        '        columns.addWidget(left,5)',path)
    s=replace_one(s,
        "        paths,_=QFileDialog.getOpenFileNames(self,'Screenshots / Bilder auswählen','','Bilder (*.png *.jpg *.jpeg *.tif *.tiff *.bmp)')",
        "        paths,_=QFileDialog.getOpenFileNames(self,'Screenshots / Bilder auswählen','','Bilder (*.png *.jpg *.jpeg *.webp *.tif *.tiff *.bmp)')",path)
    s=replace_one(s,
        '    def set_busy(self, busy:bool):',
        '    def receive_files(self,files):\n'
        '        if self.active:\n'
        '            QMessageBox.information(self,"Verarbeitung läuft",\n'
        '                "Bitte zuerst die aktuelle Verarbeitung abschließen.")\n'
        '            return\n'
        '        if files:\n'
        '            self.log(f"Drag & Drop: {len(files)} Dateien übernommen")\n'
        '            self.start("mixed",files)\n\n'
        '    def set_busy(self, busy:bool):',path)
    s=replace_one(s,
        '        for widget in self.controls:widget.setEnabled(not busy)',
        '        for widget in self.controls:widget.setEnabled(not busy)\n'
        '        self.drop_zone.setEnabled(not busy)',path)
    p.write_text(s,encoding='utf-8')

    assert Path('grid_image_parser.py').exists()
    assert Path('dropzone.py').exists()
    Path('version.py').write_text("VERSION='3.2.8'\n",encoding='utf-8')
    legacy=Path('tests/test_v322_updater.py')
    if legacy.exists():
        t=legacy.read_text(encoding='utf-8')
        old='self.assertEqual(VERSION, "3.2.7")'
        if t.count(old)!=1:raise RuntimeError('Expected v3.2.7 legacy assertion')
        legacy.write_text(t.replace(old,'self.assertEqual(VERSION, "3.2.8")'),encoding='utf-8')
    print('v3.2.8: mixed import + visual drop target + compact grid screenshot OCR')


if __name__=='__main__':patch()
