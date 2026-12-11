"""Rebuild native figure frames, report crops, and 300-dpi PNGs from the displayed data."""
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import fitz
from PIL import Image

ASSETS = Path(__file__).resolve().parent
EDITION = ASSETS.parent
ROOT = EDITION.parents[2]
REPORT = Path(os.environ.get('ECE509_REPORT', Path.home() / 'Downloads/ECE509_Final_Report.pdf'))
# Submitted report page 5, Figure 2(a), §8.3 and Table 3. CGRR's first three coordinates
# are unprinted; check their exact project CSV values against the PDF's vector path below.
DATA = {
    'hosts': [1, 2, 4, 8], 'rr': [17.94, 26.08, 41.98, 72.56],
    'cgrr': [13.48, 17.15, 24.37, 38.50],
    # Submitted report p. 5, Table 2: area kAU, power mW and path ns, respectively.
    'policies': ['RR-1', 'FAI-10', 'CGOF', 'CGRR'],
    'area': [316.55, 437.62, 436.77, 336.31], 'power': [10.33, 13.76, 13.75, 10.68],
    'path': [6.24, 23.84, 23.75, 12.35],
    # Submitted report pp. 4–5, §8.2–8.3: published effect sizes, rounded from underlying data.
    'burstCut': '46.9%', 'areaRise': '+6.24%', 'powerRise': '+3.4%', 'pathCut': '−48%',
    # Submitted report p. 3, Fig. 1(c) and §6.4: illustrative order for one aligned burst.
    'grants': [['B0','B1','B2','X'], ['B0','B1','B2','X','X']], 'rounds': [8,4],
}
# Page numbers are one based. Rectangles are PDF points from the top-left of the submitted page.
CROPS = {
    'figure-2': (5, (52,62,560,212)), 'figure-3': (5, (52,216,560,356)),
    'figure-4': (6, (52,196,560,318)), 'table-1': (4, (316,62,561,177)),
    'table-2': (5, (52,360,297,485)), 'table-3': (5, (52,487,297,592)),
    'table-4': (6, (52,62,560,194)), 'equation-2': (3, (316,417,561,602)),
    'equation-2-detail': (3, (318,494,561,526)), 'figure-3-request': (5,(136,216,308,319)),
    'figure-4-one-busy': (6,(151,206,228,280)), 'fair-queueing': (2,(316,210,562,331)),
    'class-thresholds': (3,(80,298,297,317)),
}
FRAMES = [('port-analogy',2),('time-scales',1),('grant-timeline',3),('burst-fct',2),('hardware-cost',2)]

def verify_report(doc):
    assert len(doc) == 7 and hashlib.sha256(REPORT.read_bytes()).hexdigest() == '09db7dea63a451ccb5c07e0694fb2bae38b5c4e78ed07e418e230a04d147fd5f'
    csv_file = ROOT / 'artifacts/implementation/v11-n16-rtl-20261129/rtl-summary.csv'
    with csv_file.open() as f:
        rows = {(r['policy'], int(r['n_heavy'])): float(r['fct_mean']) for r in csv.DictReader(f) if r['benchmark'] == 'B1'}
    # The known reference segment is the plotted 8(H+1) line, 16 to 72 cycles.
    lines = [s for s in doc[4].get_drawings() if len(s['items']) == 3 and 142<s['rect'].width<145 and s['rect'].y1<145]
    def ordinates(curve):
        return [curve['items'][0][1].y] + [item[2].y for item in curve['items']]
    reference = next(s for s in lines if abs(s['color'][0]-.41176)<.001)
    y16, *_, y72 = ordinates(reference)
    for key, name, color in [('rr','RR1',(0,.6196,.451)),('cgrr','CGOF (2:1, RR)',(.8353,.3686,0))]:
        values = [rows[name,h] for h in DATA['hosts']]
        assert [round(v,2) for v in values] == DATA[key]
        candidates = [s for s in lines if all(abs(a-b)<.002 for a,b in zip(s['color'],color))]
        assert any(all(abs((16+(y-y16)*56/(y72-y16))-v)<.001 for y,v in zip(ordinates(s),values)) for s in candidates)
    for col in ('area','path','power'):
        assert all(f'{v:.2f}' in doc[4].get_text(clip=fitz.Rect(*CROPS['table-2'][1])) for v in DATA[col])

def render(pptx, destination, dpi, names):
    office = Path(os.environ.get('SOFFICE',r'C:\Program Files\LibreOffice\program\soffice.exe'))
    with tempfile.TemporaryDirectory(dir=EDITION) as temp:
        profile = (Path(temp)/'lo').as_uri()
        subprocess.run([str(office),'-env:UserInstallation='+profile,'--headless','--convert-to','pdf:impress_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"false"}}','--outdir',str(pptx.parent),str(pptx)],check=True)
    pdf = pptx.with_suffix('.pdf')
    with fitz.open(pdf) as doc:
        assert len(doc)==len(names), (len(doc),len(names))
        destination.mkdir(exist_ok=True)
        for page,name in zip(doc,names):
            page.get_pixmap(dpi=dpi,alpha=False).save(destination/(name+'.png'))

def main():
    if sys.argv[1:] == ['--export']:
        deck=EDITION/'deck/ECE509_Final_Presentation.pptx'
        render(deck,deck.parent/'preview',108,[f'slide-{n:02d}' for n in range(1,27)])
        return
    with fitz.open(REPORT) as doc:
        verify_report(doc)
        dst=ASSETS/'report'; dst.mkdir(exist_ok=True)
        for name,(page,rect) in CROPS.items():
            doc[page-1].get_pixmap(clip=fitz.Rect(*rect),dpi=600).save(dst/(name+'.png'))
        sheet=Image.new('RGB',(4*365,2*480),'#cad3da')
        for page in doc:
            px=page.get_pixmap(matrix=fitz.Matrix(.59,.59));sheet.paste(Image.frombytes('RGB',(px.width,px.height),px.samples),(page.number%4*365,page.number//4*480))
        sheet.save(dst/'submitted-pages.jpg')
    (ASSETS/'figure-data.json').write_text(json.dumps(DATA,indent=2)+'\n',encoding='utf-8')
    with tempfile.TemporaryDirectory(dir=EDITION) as temp:
        tempdeck=Path(temp)/'figures.pptx'
        subprocess.run(['node',str(EDITION/'deck/build_deck.js'),'--figures-only',str(tempdeck)],check=True)
        render(tempdeck,ASSETS,300,[f'{key}-{n}' for key,count in FRAMES for n in range(1,count+1)])

if __name__=='__main__':
    main()
