"""Korsar Ergebnislisten – Qt desktop UI.

This frontend deliberately keeps the battle-tested PDF, Excel, website and ranking
routines from app.py unchanged. Communication with the backend worker goes
through the same queue, and updates are handled by update_manager.
"""
from __future__ import annotations

import json
import os
import queue
import re
import sys
import threading
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QEvent, QTimer, Qt, QUrl, QSize, Signal
from PySide6.QtGui import QDesktopServices, QFont, QIcon, QPixmap, QTextCursor, QPainter, QColor
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QDialog, QFileDialog, QFrame, QGridLayout, QLayout,
    QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox, QPlainTextEdit,
    QProgressBar, QPushButton, QScrollArea, QSizePolicy, QSpinBox,
    QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget,
    QHeaderView, QAbstractItemView, QAbstractSpinBox,
)

import app as backend
from pdf_parser import Entry, total_if_clear, clean
from update_manager import (
    check_for_update, download_verified_update, run_installer,
    PrivateRepositoryError, RELEASES_URL,
)
from version import VERSION

APP_TITLE = 'Korsar Ergebnislisten'
ACCENT = '#236d83'
STYLESHEET = r"""
QMainWindow, QWidget#Root { background: #f5f7fa; }
QScrollArea#SettingsScroll, QWidget#SettingsBody { background: transparent; border: 0px; }
QWidget { font-family: "Segoe UI", "Arial"; font-size: 10pt; color: #233848; }
QLabel#BrandTitle { font-size: 18pt; font-weight: 700; color: #192f42; }
QLabel#BrandSub { font-size: 9pt; color: #748592; }
QLabel#Overline { font-size: 8pt; font-weight: 700; color: #57879a; }
QLabel#SectionTitle { font-size: 12pt; font-weight: 700; color: #233848; }
QLabel#SectionNote { font-size: 9pt; color: #778996; }
QLabel#SmallLabel { font-size: 9pt; font-weight: 600; color: #526878; }
QLabel#Hint { font-size: 9pt; color: #718795; }
QLabel#Version { font-size: 9pt; color: #718795; }
QLabel#StateReady { color: #1c775e; font-weight: 600; }
QLabel#StateWorking { color: #196b85; font-weight: 600; }
QLabel#StateError { color: #a64c38; font-weight: 600; }
QLabel#ItemIcon { font-size: 17pt; font-weight: 600; color: #377c93; }
QFrame#Topbar { background: #ffffff; border-bottom: 1px solid #e1e8ed; }
QFrame#Panel { background: #ffffff; border: 1px solid #e0e7eb; border-radius: 12px; }
QFrame#LogPanel { background: #ffffff; border: 1px solid #e0e7eb; border-radius: 12px; }
QPushButton { background: #ffffff; color: #285068; border: 1px solid #cedbe2;
              border-radius: 8px; padding: 9px 13px; font-weight: 600; }
QPushButton:hover { background: #f0f7fa; border-color: #9dc5d1; }
QPushButton:pressed { background: #e1eff4; }
QPushButton:disabled { color: #a5b1b8; background: #f4f6f7; border-color: #e8ebee; }
QPushButton#OutlineButton { background: #f8fafb; border-color: #dae3e8; color: #34566a; }
QPushButton#OutlineButton:hover { background: #ecf5f8; border-color: #b6d2dd; }
QPushButton#PrimaryAction { background: #206f88; color: #ffffff; border: 1px solid #206f88;
                             text-align: left; padding: 16px 16px; border-radius: 10px;
                             font-size: 11pt; font-weight: 700; }
QPushButton#PrimaryAction:hover { background: #1b6079; border-color: #1b6079; }
QPushButton#PrimaryAction:pressed { background: #194f65; }
QPushButton#PrimaryAction:disabled { background: #a6c1cc; border-color: #a6c1cc; }
QPushButton#Action { background: #fafcfd; color: #253f51; border: 1px solid #dfe8ed;
                     text-align: left; padding: 14px 16px; border-radius: 10px;
                     font-size: 10pt; font-weight: 600; }
QPushButton#Action:hover { background: #eef6f9; border-color: #9ac0cf; }
QPushButton#Action:pressed { background: #e1eff4; }
QLineEdit, QSpinBox { background: #ffffff; border: 1px solid #cfdce3; border-radius: 7px;
                      padding: 9px 10px; selection-background-color: #a9d8e6; }
QLineEdit:focus, QSpinBox:focus { border: 1px solid #5f9bb2; }
QCheckBox { spacing: 9px; color: #415d70; }
QPushButton#FolderButton { background: #e6f4f8; color: #21576f; border: 1px solid #8cb7c9; font-weight: 700; }
QPushButton#FolderButton:hover { background: #d3ecf4; border-color: #5b96b1; }
QPushButton#StepButton { background: #eff5f8; color: #24485e; border: 1px solid #bed3de; border-radius: 7px; padding: 0px; font-size: 13pt; font-weight: 700; }
QPushButton#StepButton:hover { background: #d9eaf1; border-color: #73a4bb; }
QDialog, QMessageBox, QFileDialog, QInputDialog { background: #ffffff; color: #213747; }
QDialog QLabel, QMessageBox QLabel, QFileDialog QLabel, QInputDialog QLabel { background: transparent; color: #213747; font-size: 10pt; }
QDialog QCheckBox, QMessageBox QCheckBox { color: #304d60; }
QDialog QLineEdit, QFileDialog QLineEdit, QInputDialog QLineEdit, QDialog QComboBox, QDialog QSpinBox { background: #ffffff; color: #213747; border: 1px solid #bdceda; padding: 6px; }
QDialog QListView, QDialog QTreeView, QFileDialog QListView, QFileDialog QTreeView { background: #ffffff; color: #213747; alternate-background-color: #f3f7fa; selection-background-color: #d7ecf4; border: 1px solid #cbd9e1; }
QDialog QTableWidget { color: #213747; background: #ffffff; }
QDialog QHeaderView::section { color: #324c5e; background: #ebf2f6; }
QMessageBox QPushButton, QDialogButtonBox QPushButton { min-width: 90px; min-height: 28px; background: #f0f7fa; color: #28485e; border: 1px solid #b9d1de; }
QMessageBox QPushButton:hover, QDialogButtonBox QPushButton:hover { background: #dceef5; }
QToolTip { color: #213747; background: #f8fcff; border: 1px solid #b8d2df; padding: 4px; }
QPlainTextEdit { background: #fbfcfd; border: 1px solid #e2e8ec; border-radius: 8px;
                 color: #2a4555; padding: 8px; selection-background-color: #bcdce6;
                 font-family: "Consolas", "Cascadia Mono", monospace; font-size: 9pt; }
QProgressBar { border: none; background: #e5ecf0; border-radius: 3px; height: 6px; }
QProgressBar::chunk { background: #2c879c; border-radius: 3px; }
QTableWidget { background: #ffffff; alternate-background-color: #f7fafb;
               border: 1px solid #dbe5e9; gridline-color: #ebf0f3;
               selection-background-color: #cfe7f0; }
QHeaderView::section { background: #eef4f7; color: #375466; border: none;
                       border-bottom: 1px solid #d9e3e8; padding: 8px; font-weight: 700; }
QScrollBar:vertical { width: 9px; background: #f4f7f8; border: none; }
QScrollBar::handle:vertical { background: #c6d6df; border-radius: 4px; min-height: 23px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
"""


DARK_STYLESHEET = STYLESHEET + r"""
QMainWindow, QWidget#Root, QDialog { background: #18212b; }
QWidget { color: #e3eaf0; }
QLabel#BrandTitle, QLabel#SectionTitle { color: #f0f4f7; }
QLabel#BrandSub, QLabel#SectionNote, QLabel#Hint, QLabel#Version { color: #a4b7c5; }
QLabel#Overline { color: #78b9c9; }
QLabel#SmallLabel { color: #c1d2dd; }
QLabel#StateReady { color: #63c8a9; }
QLabel#StateWorking { color: #7dd0ed; }
QLabel#StateError { color: #f0a08e; }
QFrame#Topbar { background: #202c37; border-bottom: 1px solid #344450; }
QFrame#Panel, QFrame#LogPanel { background: #202d38; border: 1px solid #364956; }
QPushButton { background: #293b48; color: #ecf4f7; border: 1px solid #476070; }
QPushButton:hover { background: #344c5b; border-color: #6b9cad; }
QPushButton:pressed { background: #223b48; }
QPushButton:disabled { background: #25313a; color: #8ca0ac; border-color: #364653; }
QPushButton#OutlineButton { background: #293c49; color: #dcebf2; border-color: #507488; }
QPushButton#FolderButton { background: #28485a; color: #f1f8fb; border: 1px solid #588ba5; font-weight: 700; }
QPushButton#FolderButton:hover { background: #355b70; border-color: #7fbad3; }
QPushButton#StepButton { background: #304858; color: #eaf5fa; border: 1px solid #5b7f91; font-weight: 700; font-size: 13pt; padding: 0px; }
QPushButton#StepButton:hover { background: #3a6176; }
QPushButton#PrimaryAction { background: #176f87; color: #ffffff; border: 1px solid #348ba2; }
QPushButton#PrimaryAction:hover { background: #1c809a; }
QPushButton#Action { background: #293b48; color: #e0edf3; border: 1px solid #3e5868; }
QPushButton#Action:hover { background: #355064; border-color: #7daac0; }
QLineEdit, QSpinBox { background: #1b2832; color: #ecf3f6; border: 1px solid #536e7c; selection-background-color: #2f7288; }
QLineEdit:focus, QSpinBox:focus { border: 1px solid #77bacd; }
QCheckBox { color: #d6e5ec; }
QPlainTextEdit { background: #17222c; color: #cfdfec; border: 1px solid #3b5362; selection-background-color: #2b6278; }
QProgressBar { background: #344653; }
QProgressBar::chunk { background: #3598af; }
QTableWidget { background: #1d2a35; alternate-background-color: #243543; color: #e0edf3; border: 1px solid #455b69; gridline-color: #374b5b; selection-background-color: #315d72; }
QHeaderView::section { background: #2a3c49; color: #deedf3; border-bottom: 1px solid #435b69; }
QScrollBar:vertical { background: #253641; }
QScrollBar::handle:vertical { background: #526d7e; }
QDialog, QMessageBox, QFileDialog, QInputDialog { background: #202d38; color: #e7eff5; }
QDialog QLabel, QMessageBox QLabel, QFileDialog QLabel, QInputDialog QLabel { background: transparent; color: #e7eff5; font-size: 10pt; }
QDialog QCheckBox, QMessageBox QCheckBox { color: #dcebf2; }
QDialog QLineEdit, QFileDialog QLineEdit, QInputDialog QLineEdit, QDialog QComboBox, QDialog QSpinBox { background: #162631; color: #eaf3f8; border: 1px solid #618295; padding: 6px; }
QDialog QListView, QDialog QTreeView, QFileDialog QListView, QFileDialog QTreeView { background: #172833; color: #e7eff5; alternate-background-color: #203543; selection-background-color: #325e74; border: 1px solid #496273; }
QDialog QTableWidget { color: #e7eff5; background: #172833; }
QDialog QHeaderView::section { color: #e7eff5; background: #2b4351; }
QMessageBox QPushButton, QDialogButtonBox QPushButton { min-width: 90px; min-height: 28px; background: #304858; color: #eaf5fa; border: 1px solid #5b7f91; }
QMessageBox QPushButton:hover, QDialogButtonBox QPushButton:hover { background: #3d6579; }
QToolTip { color: #ecf4f7; background: #29404e; border: 1px solid #527284; padding: 4px; }
"""

def label(text: str, kind='Hint') -> QLabel:
    widget=QLabel(text)
    widget.setObjectName(kind)
    widget.setWordWrap(True)
    return widget


def panel(parent: QWidget | None = None, name='Panel') -> QFrame:
    frame=QFrame(parent)
    frame.setObjectName(name)
    return frame


def open_path(path: Path) -> bool:
    return QDesktopServices.openUrl(QUrl.fromLocalFile(str(path.resolve())))


class ToggleSwitch(QPushButton):
    """High-contrast keyboard-accessible on/off switch."""
    def __init__(self, accessible_name='', parent=None):
        super().__init__(parent)
        self.setCheckable(True)
        self.setFixedSize(55,30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAccessibleName(accessible_name)
        self.setToolTip(accessible_name)

    def paintEvent(self, event):
        painter=QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        on=self.isChecked()
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QColor('#267f98' if on else '#879aa7'))
        painter.drawRoundedRect(2,3,51,24,12,12)
        painter.setBrush(QColor('#ffffff'))
        painter.drawEllipse(29 if on else 5,6,18,18)
        painter.end()


class ReviewDialog(QDialog):
    """Mandatory editable OCR review, preserving the previous safety check."""
    def __init__(self, results, source, parent=None):
        super().__init__(parent)
        self.results = results
        self.source = Path(source)
        self.setWindowTitle('Erkannte Ergebnisliste prüfen')
        self.setMinimumSize(900, 590)
        self.resize(1220, 700)
        self.cols = ['Platz','Nation','Segel-Nr.','Steuermann','Vorschoter','Netto','Gesamt'] + [f'R{i}' for i in range(1,results.race_count+1)]
        root=QVBoxLayout(self);root.setSpacing(12);root.setContentsMargins(23,20,23,20)
        root.addWidget(label('OCR-KONTROLLE', 'Overline'))
        root.addWidget(label('Ergebnisliste vor dem Export prüfen', 'SectionTitle'))
        root.addWidget(label('Bitte Segelnummern, Namen, Wettfahrten und Gesamtpunkte mit dem Originalbild abgleichen. Du kannst jede Tabellenzelle direkt bearbeiten.', 'SectionNote'))
        actions=QHBoxLayout()
        original=QPushButton('Originalbild öffnen');original.clicked.connect(lambda:open_path(self.source));actions.addWidget(original)
        add=QPushButton('+ Mannschaft hinzufügen');add.clicked.connect(self.add_row);actions.addWidget(add)
        remove=QPushButton('Markierte Mannschaft löschen');remove.clicked.connect(self.delete_row);actions.addWidget(remove)
        actions.addStretch(1);root.addLayout(actions)
        self.table=QTableWidget(len(results.rows),len(self.cols))
        self.table.setHorizontalHeaderLabels(self.cols)
        self.table.setAlternatingRowColors(True)
        self.table.setSelectionBehavior(QAbstractItemView.SelectionBehavior.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SelectionMode.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.EditTrigger.DoubleClicked | QAbstractItemView.EditTrigger.EditKeyPressed)
        self.table.verticalHeader().setVisible(False)
        self.table.setWordWrap(False)
        widths=[64,74,85,155,155,75,75]+[65]*results.race_count
        for i,width in enumerate(widths):self.table.setColumnWidth(i,width)
        self.table.horizontalHeader().setStretchLastSection(False)
        for i,r in enumerate(results.rows):
            vals=[r.rank,r.country,r.sail_number,r.helm,r.crew,r.net,r.total]+r.races
            for j,val in enumerate(vals):self.table.setItem(i,j,QTableWidgetItem(str(val or '')))
        root.addWidget(self.table,1)
        self.checked=QCheckBox('Ich habe die erkannten Angaben mit dem Originalbild verglichen.')
        root.addWidget(self.checked)
        footer=QHBoxLayout();footer.addStretch(1)
        cancel=QPushButton('Abbrechen');cancel.clicked.connect(self.reject);footer.addWidget(cancel)
        save=QPushButton('Geprüfte Liste exportieren');save.setObjectName('PrimaryAction')
        save.clicked.connect(self.confirm);footer.addWidget(save)
        root.addLayout(footer)

    def add_row(self):
        row=self.table.rowCount();self.table.insertRow(row)
        for col in range(self.table.columnCount()):self.table.setItem(row,col,QTableWidgetItem(''))
        if row>0:
            try:self.table.item(row,0).setText(str(int(self.value(row-1,0))+1))
            except (ValueError,TypeError):pass
        self.table.scrollToBottom();self.table.setCurrentCell(row,0)

    def delete_row(self):
        row=self.table.currentRow()
        if row>=0:self.table.removeRow(row)

    def value(self,row,col):
        item=self.table.item(row,col)
        return clean(item.text()) if item else ''

    def confirm(self):
        if not self.checked.isChecked():
            QMessageBox.warning(self,'Bestätigung erforderlich','Bitte bestätige zuerst den Abgleich mit dem Originalbild.')
            return
        entries=[];warnings=[]
        for index in range(self.table.rowCount()):
            rank,nation,sail,helm,crew,net,total=[self.value(index,i) for i in range(7)]
            if not re.fullmatch(r'\d+',rank) or not re.fullmatch(r'[A-Za-z]{3}',nation) or not re.fullmatch(r'\d+[A-Za-z]?',sail) or not helm or not re.fullmatch(r'\d+(?:[.,]\d+)?',net):
                QMessageBox.warning(self,'Eintrag unvollständig',f'Zeile {index+1}: Platz, Nation (3 Buchstaben), Segelnummer, Steuermann und Netto prüfen.')
                return
            races=[self.value(index,i) for i in range(7,self.table.columnCount())]
            if not total:
                total,reason=total_if_clear(races)
                if reason:warnings.append(f'Platz {rank}: {reason}')
            elif not re.fullmatch(r'\d+(?:[,.]\d+)?',total):
                QMessageBox.warning(self,'Gesamtpunkte',f'Zeile {index+1}: Gesamtpunkte müssen numerisch sein.')
                return
            entries.append(Entry(rank,nation.upper(),sail,helm,crew,net,total,races))
        if not entries:
            QMessageBox.warning(self,'Leere Liste','Mindestens eine Mannschaft ist erforderlich.')
            return
        self.results.rows=entries
        self.results.warnings=list(dict.fromkeys(self.results.warnings+warnings))
        self.accept()


class KorsarWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setObjectName('MainWindow')
        self.setWindowTitle(f'{APP_TITLE} · {VERSION}')
        self.resize(1140,795)
        self.setMinimumSize(870,690)
        icon=Path(__file__).resolve().parent/'assets'/'app_icon.png'
        if icon.is_file():self.setWindowIcon(QIcon(str(icon)))
        settings=backend.load_settings()
        self.queue=queue.Queue();self.active=False
        self._construct(settings)
        self.timer=QTimer(self);self.timer.timeout.connect(self.poll_events);self.timer.start(100)
        QTimer.singleShot(1700,lambda:self.check_updates(silent=True))
        self.log('Bereit: PDF-Dateien, Bilder oder Jahresübersicht auswählen.')

    def _construct(self,settings):
        root=QWidget();root.setObjectName('Root');self.setCentralWidget(root)
        body=QVBoxLayout(root);body.setContentsMargins(0,0,0,0);body.setSpacing(0)

        top=panel(name='Topbar');top.setFixedHeight(86)
        head=QHBoxLayout(top);head.setContentsMargins(27,13,28,13);head.setSpacing(12)
        icon=QLabel();icon.setFixedSize(44,44)
        logo=Path(__file__).resolve().parent/'assets'/'app_icon.png'
        if logo.is_file():icon.setPixmap(QPixmap(str(logo)).scaled(38,38,Qt.AspectRatioMode.KeepAspectRatio,Qt.TransformationMode.SmoothTransformation))
        head.addWidget(icon)
        brand=QVBoxLayout();brand.setContentsMargins(0,0,0,0);brand.setSpacing(2)
        brand.addWidget(label('Korsar Ergebnislisten','BrandTitle'))
        brand.addWidget(label('Regatten, Jahresrangliste und druckfertige A5-Exporte','BrandSub'))
        head.addLayout(brand);head.addStretch(1)
        head.addWidget(label('Version '+VERSION,'Version'))
        self.update_btn=QPushButton('↻  Updates prüfen');self.update_btn.setObjectName('OutlineButton')
        self.update_btn.setFixedHeight(37)
        self.update_btn.clicked.connect(lambda:self.check_updates(silent=False))
        head.addWidget(self.update_btn)
        body.addWidget(top)

        content=QWidget();container=QVBoxLayout(content);container.setContentsMargins(26,22,26,17);container.setSpacing(17)
        columns=QHBoxLayout();columns.setSpacing(18)
        left=panel();left.setSizePolicy(QSizePolicy.Policy.Expanding,QSizePolicy.Policy.Preferred)
        work=QVBoxLayout(left);work.setContentsMargins(23,20,23,22);work.setSpacing(13)
        work.addWidget(label('AUSGABE','Overline'))
        work.addWidget(label('Was möchtest du erstellen?','SectionTitle'))
        work.addWidget(label('Wähle die gewünschte Verarbeitung. Die Ergebnislisten werden im festgelegten Ordner gespeichert.','SectionNote'))
        work.addSpacing(2)
        self.controls=[]
        actions=[
            ('Website auswerten  +  Jahresrangliste',self.remote,'PrimaryAction'),
            ('Nur Jahresrangliste exportieren',self.ranking_only,'Action'),
            ('PDF-Ergebnislisten importieren',self.local_pdf,'Action'),
            ('Screenshot oder Bild importieren',self.local_image,'Action'),
        ]
        for i,(title,handler,kind) in enumerate(actions):
            btn=QPushButton(title);btn.setObjectName(kind);btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(57 if i==0 else 51)
            btn.clicked.connect(handler)
            work.addWidget(btn);self.controls.append(btn)
        work.addStretch(1)
        columns.addWidget(left,5)

        # The settings need more height than the export card when the main window
        # is not maximised. Keep their true size and scroll INSIDE the card rather
        # than asking Qt to squeeze labels into other controls' rectangles.
        right=panel();right.setMinimumWidth(296)
        right_outer=QVBoxLayout(right)
        right_outer.setContentsMargins(0,0,0,0);right_outer.setSpacing(0)
        self.settings_scroll=QScrollArea(right)
        self.settings_scroll.setObjectName('SettingsScroll')
        self.settings_scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.settings_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.settings_scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.settings_scroll.setWidgetResizable(True)
        self.settings_body=QWidget()
        self.settings_body.setObjectName('SettingsBody')
        settings_layout=QVBoxLayout(self.settings_body)
        settings_layout.setContentsMargins(23,20,23,20);settings_layout.setSpacing(11)
        settings_layout.setSizeConstraint(QLayout.SizeConstraint.SetMinimumSize)
        self.settings_scroll.setWidget(self.settings_body)
        right_outer.addWidget(self.settings_scroll)
        settings_layout.addWidget(label('ARBEITSBEREICH','Overline'))
        settings_layout.addWidget(label('Einstellungen','SectionTitle'))
        settings_layout.addSpacing(8)
        settings_layout.addWidget(label('Saison','SmallLabel'))
        year_row=QHBoxLayout();year_row.setSpacing(7)
        self.year=QSpinBox();self.year.setRange(2010,2100);self.year.setValue(datetime.now().year)
        self.year.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)
        self.year.setFixedWidth(82);self.year.setFixedHeight(39);year_row.addWidget(self.year)
        self.year_minus=QPushButton('−');self.year_minus.setObjectName('StepButton')
        self.year_minus.setAccessibleName('Saison um eins verringern')
        self.year_minus.setFixedSize(37,39);self.year_minus.clicked.connect(self.year.stepDown)
        year_row.addWidget(self.year_minus)
        self.year_plus=QPushButton('+');self.year_plus.setObjectName('StepButton')
        self.year_plus.setAccessibleName('Saison um eins erhöhen')
        self.year_plus.setFixedSize(37,39);self.year_plus.clicked.connect(self.year.stepUp)
        year_row.addWidget(self.year_plus);year_row.addStretch(1);settings_layout.addLayout(year_row)
        settings_layout.addSpacing(9)
        settings_layout.addWidget(label('Ausgabeordner','SmallLabel'))
        self.folder=QLineEdit(str(settings.get('folder') or backend.DEFAULT_DEST));self.folder.setToolTip('Ausgabeordner für Excel-Dateien und Verarbeitungsprotokolle')
        settings_layout.addWidget(self.folder)
        choose=QPushButton('Ordner auswählen …');choose.setObjectName('FolderButton')
        choose.setMinimumHeight(40);choose.setCursor(Qt.CursorShape.PointingHandCursor)
        choose.clicked.connect(self.choose_folder)
        self.folder_choose=choose
        settings_layout.addWidget(choose)
        settings_layout.addSpacing(9)
        browse_row=QHBoxLayout();browse_row.setSpacing(8)
        browse_row.addWidget(label('Browser beim Abruf anzeigen','SmallLabel'))
        browse_row.addStretch(1)
        self.browser=ToggleSwitch('Browser beim Abruf anzeigen')
        self.browser.setChecked(bool(settings.get('show_browser',False)))
        self.browser.toggled.connect(lambda _:self.save_settings())
        browse_row.addWidget(self.browser);settings_layout.addLayout(browse_row)
        settings_layout.addWidget(label('Ausgeschaltet läuft der Abruf unsichtbar, ohne Browserfenster.','Hint'))
        settings_layout.addSpacing(15)
        dark_row=QHBoxLayout();dark_row.setSpacing(8)
        dark_row.addWidget(label('Dark Mode','SmallLabel'))
        dark_row.addStretch(1)
        self.dark_switch=ToggleSwitch('Dark Mode ein- oder ausschalten')
        self.dark_switch.setChecked(bool(settings.get('dark_mode',False)))
        self.dark_switch.toggled.connect(self.apply_theme)
        dark_row.addWidget(self.dark_switch);settings_layout.addLayout(dark_row)
        self.apply_theme(self.dark_switch.isChecked(),persist=False)
        settings_layout.addStretch(1)
        # Preserve readable separation at all supported screen heights, including
        # Windows display scaling 125-150%. QScrollArea exposes the overflow.
        self.settings_body.setMinimumHeight(max(490,settings_layout.sizeHint().height()))
        columns.addWidget(right,3)
        container.addLayout(columns,5)

        log_panel=panel(name='LogPanel')
        log_box=QVBoxLayout(log_panel);log_box.setContentsMargins(20,16,20,17);log_box.setSpacing(10)
        status_row=QHBoxLayout();status_row.setSpacing(12)
        status_row.addWidget(label('AKTIVITÄT','Overline'))
        status_row.addStretch(1)
        self.state=label('●  Bereit','StateReady');status_row.addWidget(self.state)
        log_box.addLayout(status_row)
        self.console=QPlainTextEdit();self.console.setReadOnly(True)
        self.console.setMinimumHeight(140)
        log_box.addWidget(self.console,1)
        self.progress=QProgressBar();self.progress.setRange(0,100);self.progress.setValue(0)
        self.progress.setTextVisible(False);self.progress.setFixedHeight(7)
        log_box.addWidget(self.progress)
        self.status=label('Bereit für den nächsten Export','Hint');log_box.addWidget(self.status)
        container.addWidget(log_panel,4)

        footer=QHBoxLayout();footer.setSpacing(10)
        folder_button=QPushButton('↗  Ausgabeordner öffnen');folder_button.setObjectName('OutlineButton')
        folder_button.clicked.connect(self.open_folder);footer.addWidget(folder_button)
        footer.addStretch(1)
        footer.addWidget(label('Ergebnislisten lokal gespeichert · Prüfhilfen im CSV-Protokoll','Hint'))
        container.addLayout(footer)
        body.addWidget(content,1)

    def apply_theme(self,dark:bool,persist=True):
        app=QApplication.instance()
        if app is not None: app.setStyleSheet(DARK_STYLESHEET if dark else STYLESHEET)
        if persist:self.save_settings()

    def log(self,message):
        self.console.appendPlainText(f'[{datetime.now():%H:%M:%S}] {message}')
        self.console.moveCursor(QTextCursor.MoveOperation.End)

    def save_settings(self):
        try:
            backend.CONFIG_PATH.parent.mkdir(parents=True,exist_ok=True)
            target=backend.CONFIG_PATH.with_suffix('.tmp')
            target.write_text(json.dumps({'folder':self.folder.text(), 'show_browser':self.browser.isChecked(), 'dark_mode':self.dark_switch.isChecked()},ensure_ascii=False,indent=2),encoding='utf-8')
            target.replace(backend.CONFIG_PATH)
        except OSError:pass

    def closeEvent(self,event):
        if self.active:
            reply=QMessageBox.question(self,'Verarbeitung läuft','Es wird noch verarbeitet. Programm wirklich schließen?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)
            if reply!=QMessageBox.StandardButton.Yes:
                event.ignore();return
        self.save_settings();event.accept()

    def choose_folder(self):
        path=QFileDialog.getExistingDirectory(self,'Ausgabeordner wählen',str(Path(self.folder.text()).expanduser()),QFileDialog.Option.DontUseNativeDialog)
        if path:self.folder.setText(path);self.save_settings()

    def open_folder(self):
        path=Path(self.folder.text()).expanduser()
        try:path.mkdir(parents=True,exist_ok=True);open_path(path)
        except OSError as exc:QMessageBox.warning(self,'Ordner öffnen',str(exc))

    def remote(self):self.start('website')
    def ranking_only(self):self.start('ranking')
    def local_pdf(self):
        paths,_=QFileDialog.getOpenFileNames(self,'Ergebnis-PDFs auswählen','','PDF (*.pdf)',options=QFileDialog.Option.DontUseNativeDialog)
        if paths:self.start('pdf',paths)
    def local_image(self):
        paths,_=QFileDialog.getOpenFileNames(self,'Screenshots / Bilder auswählen','','Bilder (*.png *.jpg *.jpeg *.tif *.tiff *.bmp)',options=QFileDialog.Option.DontUseNativeDialog)
        if paths:self.start('image',paths)

    def set_busy(self, busy:bool):
        self.active=busy
        for widget in self.controls:widget.setEnabled(not busy)
        self.update_btn.setEnabled(not busy)
        if busy:
            self.progress.setRange(0,0)
            self.state.setObjectName('StateWorking')
            self.state.setText('●  Verarbeitung läuft')
        else:
            self.progress.setRange(0,100);self.progress.setValue(0)
            self.state.setObjectName('StateReady')
            self.state.setText('●  Bereit')
        self.state.style().unpolish(self.state);self.state.style().polish(self.state)

    def start(self, mode, files=()):
        if self.active:return
        missing=backend.check_resources()
        if missing:
            QMessageBox.critical(self,'Dateien fehlen','Benötigte Vorlagen fehlen im installierten assets-Ordner:\n'+'\n'.join(missing))
            return
        try:
            year=self.year.value()
            output=Path(self.folder.text()).expanduser()
            output.mkdir(parents=True,exist_ok=True)
        except OSError as exc:
            QMessageBox.warning(self,'Ordner prüfen',str(exc));return
        self.save_settings();self.set_busy(True)
        self.status.setText('Export wird ausgeführt …')
        self.queue.put(('log',f'Start: {mode}, {year}, {output}'))
        threading.Thread(target=backend.GUI.worker, args=(self,mode,files,year,output,self.browser.isChecked()), daemon=True).start()

    def check_updates(self,silent=False):
        if self.active:
            if not silent:QMessageBox.information(self,'Updates','Bitte erst den laufenden Export abschließen.')
            return
        def work():
            try:self.queue.put(('update_check',check_for_update(VERSION),silent))
            except PrivateRepositoryError:self.queue.put(('update_private',silent))
            except Exception as exc:self.queue.put(('update_check_error',str(exc),silent))
        threading.Thread(target=work,daemon=True).start()

    def begin_update(self,release):
        if self.active:return
        self.status.setText(f'Update {release.version} wird geladen und verifiziert …')
        def work():
            try:self.queue.put(('update_ready',download_verified_update(release)))
            except Exception as exc:self.queue.put(('update_error',str(exc)))
        threading.Thread(target=work,daemon=True).start()

    def poll_events(self):
        while True:
            try:msg=self.queue.get_nowait()
            except queue.Empty:return
            kind=msg[0]
            if kind=='log':self.log(msg[1])
            elif kind=='review':
                _,results,source,event,answer=msg
                dlg=ReviewDialog(results,source,self)
                accepted=dlg.exec()==QDialog.DialogCode.Accepted
                answer.append(accepted);event.set()
            elif kind=='done':
                _,good,bad,review,path=msg
                self.set_busy(False)
                self.status.setText(f'Fertig · {good} Excel-Dateien · {review} zur Kontrolle · {bad} Fehler')
                if bad:self.state.setObjectName('StateError');self.state.setText('●  Fehler prüfen')
                self.state.style().unpolish(self.state);self.state.style().polish(self.state)
                QMessageBox.information(self,'Verarbeitung abgeschlossen',f'{good} Excel-Dateien erstellt.\n{review} Liste(n) zur Kontrolle markiert.\n{bad} Fehler.\n\nProtokoll:\n{path}')
            elif kind=='update_private':
                _,silent=msg
                if not silent:
                    response=QMessageBox.question(self,'Updates über GitHub',
                        'Das GitHub-Repository ist privat. Deshalb kann die App die Releases nicht ohne Anmeldung direkt herunterladen.\n\n'
                        'Soll ich deine GitHub-Releases im Browser öffnen? Dort kannst du die neue Setup-Datei herunterladen.',
                        QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)
                    if response==QMessageBox.StandardButton.Yes:QDesktopServices.openUrl(QUrl(RELEASES_URL))
            elif kind=='update_check':
                _,release,silent=msg
                if release is None:
                    if not silent:QMessageBox.information(self,'Updates',f'Version {VERSION} ist aktuell.')
                elif not self.active:
                    ok=QMessageBox.question(self,'Update verfügbar',
                        f'Version {release.version} ist verfügbar (installiert: {VERSION}).\n\n{release.notes[:350]}\n\nJetzt herunterladen und installieren?',
                        QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)
                    if ok==QMessageBox.StandardButton.Yes:self.begin_update(release)
                else:self.log(f'Update {release.version} verfügbar – später über Updates prüfen installieren.')
            elif kind=='update_check_error':
                _,error,silent=msg
                if not silent:QMessageBox.warning(self,'Update-Prüfung fehlgeschlagen','Konnte GitHub-Releases nicht abrufen. Bitte Internetverbindung prüfen.\n\n'+error)
            elif kind=='update_ready':
                _,exe=msg
                try:self.save_settings();run_installer(exe);self.close()
                except Exception as exc:QMessageBox.critical(self,'Update fehlgeschlagen',str(exc))
            elif kind=='update_error':
                _,error=msg
                self.status.setText('Update fehlgeschlagen · Programm bleibt unverändert')
                QMessageBox.critical(self,'Update-Fehler',error)


def ui_self_test():
    app=QApplication.instance() or QApplication(['korsar-ui-test'])
    app.setStyleSheet(STYLESHEET)
    window=KorsarWindow()
    window.timer.stop()
    window.hide()
    assert len(window.controls)==4
    assert window.update_btn.isVisibleTo(window) is False or window.update_btn.text().startswith('↻')
    assert window.year.value()>=2026
    assert window.folder.text()
    assert 'Korsar' in window.windowTitle()
    assert window.dark_switch.isCheckable() and window.browser.isCheckable()
    assert window.year.buttonSymbols()==QAbstractSpinBox.ButtonSymbols.NoButtons
    assert window.year_plus.text()=='+' and window.year_minus.text()=='−'
    assert 'QMessageBox QLabel' in STYLESHEET and 'QMessageBox QLabel' in DARK_STYLESHEET
    window.log('Selbsttest der Oberfläche OK')
    window.close()
    print('Korsar Qt-UI: vier Aktionen, Einstellungen, Protokoll und Update-Knopf OK')
    return 0


def main(argv=None):
    argv=argv if argv is not None else sys.argv[1:]
    if '--self-test' in argv:
        return ui_self_test()
    app=QApplication(sys.argv)
    app.setApplicationName(APP_TITLE)
    app.setStyle('Fusion')
    app.setStyleSheet(STYLESHEET)
    window=KorsarWindow();window.show()
    return app.exec()


if __name__=='__main__':
    raise SystemExit(main())