"""Regression tests: the website's 'Gew.' count determines the print cutline."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import TestCase
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from excel_export import tag
from ranking import RankingEntry, parse_ranking_rows, RANKING_JS
from ranking_export import build_ranking_xlsx


class RankingSeparatorTests(TestCase):
    def test_gew_column_is_extracted_and_parsed(self):
        self.assertIn('gewertet:indexOf(headings', RANKING_JS)
        self.assertIn('gewertet:map.gewertet>=0', RANKING_JS)
        rows,errors=parse_ranking_rows([
            {'position':'1','last':'Braun','first':'Silja','sail':'GER 3837',
             'crew':['Braun, Jonna'],'points':'134,00','gewertet':'26'},
            {'position':'2','last':'Thieme','first':'Uta','sail':'GER 3820',
             'crew':['Thieme, Frank'],'points':'132.78','gewertet':'8'},
        ])
        self.assertEqual(errors,[])
        self.assertEqual([x.gewertet for x in rows],[26,8])
        self.assertEqual([x.points for x in rows],[134,132.78])

    def test_red_line_only_above_first_gew_lte_8(self):
        entries=[
            RankingEntry(1,'GER','3837','Silja Braun','Jonna Braun',134,26),
            RankingEntry(2,'GER','3820','Uta Thieme','Frank Thieme',133,9),
            RankingEntry(3,'GER','3835','Dirk Braun','Jürgen Kruck',129,8),
            RankingEntry(4,'GER','3822','Guido Barth','Sascha Broy',123,6),
        ]
        with TemporaryDirectory() as td:
            out=Path(td)/'ranking.xlsx'
            build_ranking_xlsx(entries,out,2026)
            with ZipFile(out) as z:
                self.assertIsNone(z.testzip())
                sheet=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
                styles=ET.fromstring(z.read('xl/styles.xml'))
                self.assertIn('xl/drawings/drawing1.xml',z.namelist())
            rows=sheet.find(tag('sheetData'))
            self.assertIn('Vorschoter',' '.join(rows[0].itertext()))
            self.assertNotIn('Mitsegler',' '.join(rows[0].itertext()))
            self.assertEqual([int(x.get('r')) for x in rows],[1,2,3,4,5,7])
            xfs=styles.find(tag('cellXfs'))
            borders=styles.find(tag('borders'))
            self.assertEqual(int(xfs.get('count')),len(xfs))
            self.assertEqual(int(borders.get('count')),len(borders))
            def is_red(c):
                xf=xfs[int(c.get('s','0'))]
                border=borders[int(xf.get('borderId','0'))]
                top=border.find(tag('top'))
                if top is None or top.get('style')!='medium':return False
                color=top.find(tag('color'))
                return color is not None and color.get('rgb')=='FFCC0000'
            self.assertEqual([sum(is_red(c) for c in r.findall(tag('c'))) for r in rows[:-1]],
                             [0,0,0,5,0])

    def test_missing_gew_has_no_false_cutline(self):
        with TemporaryDirectory() as td:
            for count in (None,10):
                out=Path(td)/f'count_{count}.xlsx'
                build_ranking_xlsx([
                    RankingEntry(1,'GER','3837','Silja Braun','Jonna Braun',134,count)
                ],out,2026)
                with ZipFile(out) as z:
                    sheet=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
                    styles=ET.fromstring(z.read('xl/styles.xml'))
                xfs=styles.find(tag('cellXfs'))
                borders=styles.find(tag('borders'))
                for c in sheet.find(tag('sheetData'))[1].findall(tag('c')):
                    border=borders[int(xfs[int(c.get('s','0'))].get('borderId','0'))]
                    top=border.find(tag('top'))
                    self.assertFalse(top is not None and top.get('style')=='medium'
                                     and top.find(tag('color')) is not None
                                     and top.find(tag('color')).get('rgb')=='FFCC0000')
