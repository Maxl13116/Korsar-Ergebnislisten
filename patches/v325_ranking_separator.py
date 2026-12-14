"""Add the Gew. <= 8 cutline and the Vorschoter heading to the year ranking.

Patch runs after v3.2.4 sources are extracted and the earlier v3.2.x
patches have been applied.  The regatta-result exporter is not changed.
"""
from pathlib import Path


def replace_once(source: str, old: str, new: str, filename: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f'{filename}: expected one occurrence, found {count}: {old[:80]!r}')
    return source.replace(old, new, 1)


def patch() -> None:
    filename = 'ranking.py'
    path = Path(filename)
    source = path.read_text(encoding='utf-8')
    changes = [
        (
            '    points: float\n',
            '    points: float\n    gewertet: int | None = None  # "Gew." on the ranking website\n',
        ),
        (
            '            crew:indexOf(headings,/^(mitsegler|mitseglerin|crew|vorschoter)\\b/),\n'
            '            points:indexOf(headings,/^(punkte|points)\\b/)\n',
            '            crew:indexOf(headings,/^(mitsegler|mitseglerin|crew|vorschoter)\\b/),\n'
            '            points:indexOf(headings,/^(punkte|points)\\b/),\n'
            '            gewertet:indexOf(headings,/^(gew\\.?|gewertet|gewertete?)($|\\s|\\.)/)\n',
        ),
        (
            '        if (Object.values(map).some(x=>x<0)) continue;',
            "        if (Object.entries(map).some(([key,idx])=>key!=='gewertet' && idx<0)) continue;",
        ),
        (
            '                points:text(map.points)\n',
            '                points:text(map.points),\n'
            '                gewertet:map.gewertet>=0 ? text(map.gewertet) : null\n',
        ),
        (
            '    return float(s)\n\n\ndef parse_ranking_rows(raw_rows):',
            "    return float(s)\n\n\n"
            "def _parse_gewertet(value):\n"
            "    \"\"\"Return the number from the website's 'Gew.' column, or None.\"\"\"\n"
            "    if value is None or str(value).strip() in ('', '-', '—'):\n"
            "        return None\n"
            "    s=re.sub(r'\\s+', '', str(value))\n"
            "    if not re.fullmatch(r'\\d+',s):\n"
            "        raise ValueError(f'Gew. nicht eindeutig ganzzahlig: {value!r}')\n"
            "    return int(s)\n\n\n"
            "def parse_ranking_rows(raw_rows):",
        ),
        (
            "            points=_parse_points(raw['points'])\n"
            "            key=(pos,nation,sail,first.casefold(),last.casefold())",
            "            points=_parse_points(raw['points'])\n"
            "            try:\n"
            "                gewertet=_parse_gewertet(raw.get('gewertet'))\n"
            "            except ValueError as exc:\n"
            "                errors.append(f'Tabellenzeile {i}: {exc}')\n"
            "                gewertet=None\n"
            "            key=(pos,nation,sail,first.casefold(),last.casefold())",
        ),
        (
            "entries.append(RankingEntry(pos,nation,sail,f'{first} {last}',_dedup_crews(raw.get('crew') or []),points))",
            "entries.append(RankingEntry(pos,nation,sail,f'{first} {last}',_dedup_crews(raw.get('crew') or []),points,gewertet))",
        ),
        (
            '            entries,errors=parse_ranking_rows(all_rows)\n            return entries,errors',
            "            entries,errors=parse_ranking_rows(all_rows)\n"
            "            if all(e.gewertet is None for e in entries):\n"
            "                errors.append('Spalte Gew. nicht auslesbar; rote Trennlinie fehlt.')\n"
            "            else:\n"
            "                first_low=next((i for i,e in enumerate(entries) if e.gewertet is not None and e.gewertet<=8),None)\n"
            "                if first_low is not None and any(e.gewertet is None for e in entries[:first_low]):\n"
            "                    errors.append('Gew. ist vor der Grenze teilweise unbekannt; rote Trennlinie bitte prüfen.')\n"
            "            return entries,errors",
        ),
    ]
    for old, new in changes:
        source = replace_once(source, old, new, filename)
    path.write_text(source, encoding='utf-8')

    filename = 'ranking_export.py'
    path = Path(filename)
    source = path.read_text(encoding='utf-8')
    changes = [
        (
            '"""Export Pos / Segel-Nr / Name / Mitsegler / Punkte, no repeated headers.',
            '"""Export Pos / Segel-Nr / Name / Vorschoter / Punkte, no repeated headers.',
        ),
        (
            "    labels=['Pos.','Segel-Nr.','Name','Mitsegler','Punkte']",
            "    labels=['Pos.','Segel-Nr.','Name','Vorschoter','Punkte']",
        ),
        (
            "    flag_anchors=[]\n    for rowid,entry in enumerate(entries,2):",
            "    # First ranking row with 8 or fewer scored races (the website's 'Gew.' column).\n"
            "    # Position is the table order, not a threshold on the boat's points/rank.\n"
            "    first_low=next((i for i,e in enumerate(entries) if e.gewertet is not None and e.gewertet<=8),None)\n"
            "    borders=styles.find(tag('borders'))\n"
            "    if borders is None:raise ValueError('Excel-Vorlage enthält keine Zellrahmen')\n"
            "    cut_styles={}\n"
            "    def red_top_style(style_id):\n"
            "        base=int(style_id)\n"
            "        if base in cut_styles:return cut_styles[base]\n"
            "        new_xf=deepcopy(xfs[base])\n"
            "        old_border_id=int(new_xf.get('borderId','0'))\n"
            "        new_border=deepcopy(borders[old_border_id])\n"
            "        top=new_border.find(tag('top'))\n"
            "        if top is None:\n"
            "            top=ET.Element(tag('top'))\n"
            "            # Preserve the OOXML child ordering (top comes before bottom).\n"
            "            for after in ('bottom','diagonal','vertical','horizontal'):\n"
            "                following=new_border.find(tag(after))\n"
            "                if following is not None:\n"
            "                    new_border.insert(list(new_border).index(following),top)\n"
            "                    break\n"
            "            else:new_border.append(top)\n"
            "        else:top.clear()\n"
            "        top.set('style','medium')\n"
            "        ET.SubElement(top,tag('color'),{'rgb':'FFCC0000'})\n"
            "        new_xf.set('borderId',str(len(borders)))\n"
            "        new_xf.set('applyBorder','1')\n"
            "        borders.append(new_border)\n"
            "        cut_styles[base]=str(len(xfs))\n"
            "        xfs.append(new_xf)\n"
            "        return cut_styles[base]\n\n"
            "    flag_anchors=[]\n    for rowid,entry in enumerate(entries,2):",
        ),
        (
            '            row.append(cell(row,col,val,style))\n        sdata.append(row)',
            "            if first_low is not None and rowid==first_low+2:\n"
            "                style=red_top_style(style)\n"
            "            row.append(cell(row,col,val,style))\n"
            "        sdata.append(row)",
        ),
        (
            '    last=len(entries)+1\n    footer_row_id=last+2',
            "    # Store every newly created border/cell style before exporting OOXML.\n"
            "    borders.set('count',str(len(borders)))\n"
            "    xfs.set('count',str(len(xfs)))\n"
            "    parts['xl/styles.xml']=ET.tostring(styles,encoding='utf-8',xml_declaration=True)\n\n"
            "    last=len(entries)+1\n    footer_row_id=last+2",
        ),
    ]
    for old, new in changes:
        source = replace_once(source, old, new, filename)
    path.write_text(source, encoding='utf-8')

    version = Path('version.py')
    version.write_text("VERSION='3.2.5'\n", encoding='utf-8')
    older_test = Path('tests/test_v322_updater.py')
    if older_test.exists():
        old = older_test.read_text(encoding='utf-8')
        if 'self.assertEqual(VERSION, "3.2.4")' not in old:
            raise RuntimeError('Expected v3.2.4 version assertion not found')
        older_test.write_text(old.replace('self.assertEqual(VERSION, "3.2.4")',
                                        'self.assertEqual(VERSION, "3.2.5")'), encoding='utf-8')
    print('v3.2.5: Gew. in ranking scraper; red divider at first <=8; Vorschoter header.')


if __name__ == '__main__':
    patch()
