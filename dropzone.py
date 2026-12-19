"""Drag-and-drop panel for Korsar PDF and screenshot imports (Qt/PySide6)."""
from pathlib import Path
from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QVBoxLayout, QLabel, QPushButton, QFileDialog


class FileDropArea(QFrame):
    """Supports multiple mixed PDFs and images from Windows Explorer."""
    filesDropped = Signal(list)
    ACCEPT = {'.pdf', '.png', '.jpg', '.jpeg', '.webp', '.bmp', '.tif', '.tiff'}

    def __init__(self,parent=None):
        super().__init__(parent)
        self.setObjectName('DropArea')
        self.setAcceptDrops(True)
        self.setProperty('dragging',False)
        self.setAccessibleName('PDFs und Bilder per Drag-and-drop importieren')
        self.setMinimumHeight(72)
        layout=QVBoxLayout(self)
        layout.setContentsMargins(11,8,11,8)
        layout.setSpacing(5)
        title=QLabel('PDFs und Bilder hierher ziehen')
        title.setObjectName('DropHint')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        select=QPushButton('Dateien auswählen …')
        select.setObjectName('OutlineButton')
        select.setFixedHeight(31)
        select.clicked.connect(self.choose_files)
        layout.addWidget(select)

    @classmethod
    def paths_from_urls(cls,urls):
        """Keep valid, unique files in Explorer's original order."""
        seen=set();valid=[]
        for url in urls:
            if not url.isLocalFile():continue
            p=Path(url.toLocalFile())
            if not p.is_file() or p.suffix.lower() not in cls.ACCEPT:continue
            key=str(p.resolve()).casefold()
            if key not in seen:
                seen.add(key)
                valid.append(str(p))
        return valid

    def _feedback(self,active):
        self.setProperty('dragging',bool(active))
        self.style().unpolish(self)
        self.style().polish(self)

    def dragEnterEvent(self,event):
        if event.mimeData().hasUrls() and self.paths_from_urls(event.mimeData().urls()):
            self._feedback(True);event.acceptProposedAction()
        else:event.ignore()

    def dragMoveEvent(self,event):
        if event.mimeData().hasUrls() and self.paths_from_urls(event.mimeData().urls()):
            event.acceptProposedAction()
        else:event.ignore()

    def dragLeaveEvent(self,event):
        self._feedback(False);event.accept()

    def dropEvent(self,event):
        self._feedback(False)
        files=self.paths_from_urls(event.mimeData().urls())
        if files:self.filesDropped.emit(files);event.acceptProposedAction()
        else:event.ignore()

    def choose_files(self):
        files,_=QFileDialog.getOpenFileNames(self,'PDFs oder Bilder auswählen','',
            'Ergebnislisten (*.pdf *.png *.jpg *.jpeg *.webp *.bmp *.tif *.tiff)')
        if files:self.filesDropped.emit(files)
