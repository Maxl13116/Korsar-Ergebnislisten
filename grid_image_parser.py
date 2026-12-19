"""OCR for screenshot result tables: Nr | Segel Nummer | Mannschaft | Verein | T. | N. | R1 ..."""
from collections import defaultdict
from pathlib import Path
from tempfile import TemporaryDirectory
import os,re,subprocess
from PIL import Image
from pdf_parser import Entry, Results, pretty_name, parse_sail, numscore, clean

def words_from_tsv(tsv, scale):
    out=[]
    for t in tsv:
        if str(t.get('level'))!='5' or not clean(t.get('text')):continue
        try:
            if float(t.get('conf','-1'))<12:continue
            x=float(t['left'])/scale;y=float(t['top'])/scale
            w=float(t['width'])/scale;h=float(t['height'])/scale
        except (ValueError,TypeError,KeyError):continue
        out.append(dict(text=clean(t['text']),x=x+w/2,left=x,right=x+w,y=y,bottom=y+h,
                        key=(t.get('block_num'),t.get('par_num'),t.get('line_num'))))
    return out

def norm(s):return re.sub(r'[^a-z0-9]','',s.casefold())

def find_header(words):
    lines=defaultdict(list)
    for w in words:lines[w['key']].append(w)
    for row in sorted(lines.values(),key=lambda z:min(w['y'] for w in z)):
        txt=''.join(norm(w['text']) for w in row)
        if not all(token in txt for token in ('segel','mannschaft','verein','r1')):continue
        h={}
        for w in row:
            s=norm(w['text'])
            if s in ('nr','rang','platz'):h['rank']=w
            elif s.startswith('segel'):h['sail']=w
            elif s=='mannschaft':h['team']=w
            elif s=='verein':h['club']=w
            elif s in ('t','total'):h['total']=w
            elif s in ('n','netto'):h['net']=w
            elif re.fullmatch(r'r\d{1,2}',s):h[s]=w
        if not all(k in h for k in ('rank','sail','team','club','total','net','r1')):return None
        h['races']=sorted((int(k[1:]),v) for k,v in h.items() if re.fullmatch(r'r\d{1,2}',k))
        if [n for n,_ in h['races']]!=list(range(1,len(h['races'])+1)):
            raise ValueError('Wettfahrtspalten in Bild nicht vollständig erkannt.')
        h['bottom']=max(w['bottom'] for w in row)
        return h
    return None

def join(ws):return clean(' '.join(t['text'] for t in sorted(ws,key=lambda w:(w['y'],w['left']))))

def ocr_names(path, executable):
    cmd=executable();env=os.environ.copy();data=Path(cmd).resolve().parent/'tessdata'
    if data.is_dir():env['TESSDATA_PREFIX']=str(data)
    for lang in ('deu+eng','eng'):
        p=subprocess.run([cmd,str(path),'stdout','-l',lang,'--psm','6'],capture_output=True,
                         text=True,encoding='utf-8',errors='replace',env=env,timeout=40)
        if p.returncode==0:return [clean(v) for v in p.stdout.splitlines() if clean(v)]
    return []

def fixscore(text,expected,rank,label,warnings):
    s=clean(text).replace(' ','')
    if not s:
        warnings.append(f'Platz {rank}: {label} nicht erkannt')
        return ''
    if expected is not None and re.fullmatch(r'\d{2,4}',s) and abs(int(s)/10-expected)<0.02:
        return str(int(expected)) if expected.is_integer() else str(round(expected,2))
    if not re.fullmatch(r'\d+(?:[.,]\d+)?',s):warnings.append(f'Platz {rank}: {label} OCR-Wert prüfen: {s}')
    return s

def try_grid_image(path, override_title='', *, read_tsv, find_tesseract):
    """Returns a manually reviewable Results object or None for other layouts."""
    path=Path(path)
    with Image.open(path) as im: original=im.convert('RGB')
    if not (200<=original.width<=10000 and 100<=original.height<=20000):
        raise ValueError('Bildauflösung für die OCR-Auswertung ungeeignet')
    factor=3 if original.width<1600 else (2 if original.width<2800 else 1)
    with TemporaryDirectory(prefix='korsar_ocr_') as td:
        td=Path(td)
        enlarged=td/'screen.png'
        original.resize((original.width*factor,original.height*factor),Image.Resampling.LANCZOS).save(enlarged)
        words=words_from_tsv(read_tsv(enlarged),factor)
        h=find_header(words)
        if h is None:return None
        rank_cut=min(48,max(28,h['sail']['left']-8))
        ranks=sorted((w for w in words if w['y']>h['bottom']+8 and w['x']<rank_cut and
                      re.fullmatch(r'\d{1,3}',w['text'])),key=lambda w:w['y'])
        ranks=[w for i,w in enumerate(ranks) if i==0 or w['y']-ranks[i-1]['y']>12]
        if not ranks:raise ValueError('Tabellenformat erkannt, aber keine Platzierungen lesbar.')
        team_l=max(0,int(h['team']['left'])-5)
        team_r=min(original.width,int(h['club']['left'])-3)
        columns=[('total',h['total']['x']),('net',h['net']['x'])]
        columns += [(f'r{n}',w['x']) for n,w in h['races']]
        start_numeric=(h['club']['x']+h['total']['x'])/2
        warnings=['Screenshot/OCR: alle Angaben im Editor mit dem Originalbild vergleichen.']
        participants=[]
        for i,rankword in enumerate(ranks):
            rank=rankword['text'];start=rankword['y']-11
            end=ranks[i+1]['y']-10 if i+1<len(ranks) else original.height
            row=[w for w in words if start<=w['y']<end]
            sails=[w for w in row if h['sail']['left']<=w['x']<team_l+2]
            sail_text=join(sails)
            matched=re.search(r'\b([A-Z]{3})\s*[-–]?\s*(\d{2,7}[A-Z]?)\b',sail_text.upper())
            country,sail=parse_sail(matched.group() if matched else '')
            if not country:warnings.append(f'Platz {rank}: Segelnummer nicht eindeutig: {sail_text!r}')
            region=original.crop((team_l,max(0,int(start)),team_r,min(original.height,int(end))))
            name_file=td/f'name{i}.png';k=4 if region.width<250 else 2
            region.resize((region.width*k,region.height*k),Image.Resampling.LANCZOS).save(name_file)
            names=ocr_names(name_file,find_tesseract)
            if not names:
                by_line=defaultdict(list)
                for w in row:
                    if team_l<=w['x']<team_r:by_line[int(round(w['y']/8))*8].append(w)
                names=[join(by_line[y]) for y in sorted(by_line)]
            helm=pretty_name(names[0]) if names else ''
            crew=pretty_name(' '.join(names[1:])) if len(names)>1 else ''
            if not helm or not crew:warnings.append(f'Platz {rank}: Mannschaftsnamen nicht vollständig erkannt')
            bycol=defaultdict(list)
            for w in row:
                if w['x'] <= start_numeric or w['y']>rankword['y']+18:continue
                closest=min(columns,key=lambda c:abs(c[1]-w['x']))[0]
                bycol[closest].append(w)
            cells={name:join(bycol[name]) for name,_ in columns}
            races=[cells.get(f'r{n}','') for n,_ in h['races']]
            nums=[numscore(v) for v in races]
            expected=sum(nums) if nums and all(x is not None for x in nums) else None
            total=fixscore(cells['total'],expected,rank,'Gesamt',warnings)
            net=fixscore(cells['net'],expected,rank,'Netto',warnings)
            for n,raw in enumerate(races,1):
                if not raw:warnings.append(f'Platz {rank}: R{n} nicht erkannt')
            participants.append(Entry(rank,country,sail,helm,crew,net,total,races))
    return Results(override_title or path.stem,participants,len(h['races']),warnings,
                   class_filtered=False,source_type='Screenshot/OCR',manual_review=True)
