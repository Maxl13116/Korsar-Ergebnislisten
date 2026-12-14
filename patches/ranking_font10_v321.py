"""Apply a minimal 10-point ranking-font update to the v3.2.0 build sources."""
from pathlib import Path
from sys import argv


def patch():
    path=Path('ranking_export.py')
    original=path.read_text(encoding='utf-8')
    edits=[
        ('return max(29, min(118, 12.5*n+12))',
         'return max(31, min(142, 16*n+13))'),
        ('    # Small, printable hyperlink at the bottom of the full ranking.\n',
         "    # Year-ranking only: font size 10 pt for ranking cells.\n"
         "    # The original regatta exporter/template are not altered.\n"
         "    fonts=styles.find(tag('fonts'))\n"
         "    if fonts is None:raise ValueError('Excel-Vorlage enthält keine Schriften')\n"
         "    for font in fonts:\n"
         "        size=font.find(tag('sz'))\n"
         "        if size is not None and float(size.get('val','10')) < 10:\n"
         "            size.set('val','10')\n"
         "    # Readable hyperlink at the bottom of the full ranking.\n"),
        ("ET.SubElement(link_font,tag('sz'),{'val':'8'})",
         "ET.SubElement(link_font,tag('sz'),{'val':'10'})"),
    ]
    for before,after in edits:
        if before not in original:
            raise RuntimeError(f'Erwartete Quelltextstelle fehlt: {before!r}')
        original=original.replace(before,after,1)
    path.write_text(original,encoding='utf-8')
    Path('version.py').write_text("VERSION='3.2.1'\n",encoding='utf-8')
    print('Jahresrangliste jetzt Schriftgröße 10 pt; Version 3.2.1')


def verify():
    from tempfile import TemporaryDirectory
    from zipfile import ZipFile
    from xml.etree import ElementTree as ET
    from ranking import RankingEntry
    from ranking_export import build_ranking_xlsx
    with TemporaryDirectory() as d:
        path=Path(d)/'rangliste.xlsx'
        entries=[RankingEntry(1,'GER','3837','Silja Braun','Jonna Braun',134.00),
                 RankingEntry(2,'GER','3820','Uta Thieme','Frank Thieme',132.78)]
        build_ranking_xlsx(entries,path,2026)
        n='{http://schemas.openxmlformats.org/spreadsheetml/2006/main}'
        with ZipFile(path) as z:
            styles=ET.fromstring(z.read('xl/styles.xml'))
            sheet=ET.fromstring(z.read('xl/worksheets/sheet1.xml'))
        fonts=styles.find(n+'fonts')
        xfs=styles.find(n+'cellXfs')
        checked=0
        for row in sheet.find(n+'sheetData'):
            for cell in row.findall(n+'c'):
                xf=xfs[int(cell.get('s','0'))]
                font=fonts[int(xf.get('fontId','0'))]
                size=font.find(n+'sz')
                assert size is not None and float(size.get('val'))==10, cell.get('r')
                checked+=1
        assert checked==16, checked
        print(f'Excel-Schrifttest erfolgreich: {checked} Zellen, alle 10 pt')


if __name__=='__main__':
    verify() if '--verify' in argv else patch()
