"""OCR and drag/drop regression tests. All imports remain manually reviewable."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from unittest.mock import patch

from PIL import Image
from PySide6.QtCore import QUrl
from PySide6.QtWidgets import QApplication

from dropzone import FileDropArea
from grid_image_parser import try_grid_image
import app_qt
import app as backend


def token(text,x,y,line,*,width=None):
    """Tesseract TSV word at 3x screenshot scale."""
    w=width if width is not None else max(12,6*len(text))
    return dict(level='5',conf='98',text=text,left=str(x*3),top=str(y*3),
                width=str(w*3),height=str(10*3),
                block_num='1',par_num='1',line_num=str(line))


class DragDropTests(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app=QApplication.instance() or QApplication(['dragdrop-test'])

    def test_file_filter_and_mixed_file_order(self):
        with TemporaryDirectory() as td:
            a=Path(td)/'Regatta.PDF'
            b=Path(td)/'Screenshot.WEBP'
            c=Path(td)/'notes.txt'
            for p in (a,b,c):p.write_bytes(b'file')
            data=[QUrl.fromLocalFile(str(a)),QUrl.fromLocalFile(str(b)),
                  QUrl.fromLocalFile(str(c)),QUrl('https://example.org/a.pdf'),
                  QUrl.fromLocalFile(str(a))]
            self.assertEqual(FileDropArea.paths_from_urls(data),[str(a),str(b)])
            self.assertIn('.pdf',FileDropArea.ACCEPT)
            self.assertIn('.webp',FileDropArea.ACCEPT)
            self.assertIn('mixed',__import__('inspect').getsource(backend.GUI.worker))

    def test_dropzone_is_visible_in_app(self):
        with TemporaryDirectory() as td:
            with patch.object(backend,'load_settings',return_value={'folder':td,'show_browser':False,'dark_mode':False}), \
                 patch.object(backend,'CONFIG_PATH',Path(td)/'settings.json'):
                win=app_qt.KorsarWindow()
                win.timer.stop()
                win.resize(900,760)
                win.show()
                self.app.processEvents()
                self.assertTrue(win.drop_zone.acceptDrops())
                self.assertTrue(win.drop_zone.isVisible())
                self.assertTrue(win.actions_scroll.widgetResizable())
                win.close()


class GridResultsTests(TestCase):
    def test_compact_mannschaft_totals_and_nettos(self):
        with TemporaryDirectory() as td:
            image=Path(td)/'screenshot.webp'
            Image.new('RGB',(1092,200),'white').save(image)
            words=[]
            # Header: same coordinate system as the real manage2sail layout.
            for s,x,w in [('Nr',15,14),('SegelNummer',52,80),
                          ('Mannschaft',155,72),('Verein',294,48),
                          ('T.',572,18),('N.',609,18),
                          ('R1',762,18),('R2',1033,18)]:
                words.append(token(s,x,8,1,width=w))
            for row,(rank,sail,total,net,r1,r2) in enumerate([
                ('1','3837','40','4.0','1.0','3.0'),
                ('2','3835','40','40','2.0','2.0'),
            ]):
                y=40+49*row
                for text,x,w in [(rank,23,9),('GER',82,23),(sail,112,23),
                                 ('Silja',157,32),('BRAUN',196,38),('BSV',297,24),
                                 (total,575,14),(net,612,14),
                                 (r1,765,15),(r2,1035,15)]:
                    words.append(token(text,x,y,2+row,width=w))
            with patch('grid_image_parser.ocr_names',side_effect=[
                ['Silja BRAUN','Jonna BRAUN'],
                ['Dirk BRAUN','Jürgen KRUCK'],
            ]):
                result=try_grid_image(image,'Testregatta',
                    read_tsv=lambda _:words,
                    find_tesseract=lambda:'tesseract')
            self.assertEqual(result.title,'Testregatta')
            self.assertEqual(result.race_count,2)
            self.assertEqual(len(result.rows),2)
            self.assertTrue(result.manual_review)
            self.assertEqual(result.rows[0].sail_number,'3837')
            self.assertEqual(result.rows[0].helm,'Silja Braun')
            self.assertEqual(result.rows[0].crew,'Jonna Braun')
            self.assertEqual(result.rows[0].total,'4')
            self.assertEqual(result.rows[0].net,'4.0')
            self.assertEqual(result.rows[1].total,'4')
            self.assertEqual(result.rows[1].net,'4')

    def test_other_image_layout_falls_back_to_old_parser(self):
        with TemporaryDirectory() as td:
            image=Path(td)/'other.png'
            Image.new('RGB',(600,200),'white').save(image)
            result=try_grid_image(image,
                read_tsv=lambda _:[token('other',20,10,1)],
                find_tesseract=lambda:'tesseract')
            self.assertIsNone(result)
