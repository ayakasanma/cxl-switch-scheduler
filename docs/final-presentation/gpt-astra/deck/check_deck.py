"""Check saved notes, datasets, page counts, bounds and final renders. Run from any directory."""
from pathlib import Path
import re
from zipfile import ZipFile
from xml.etree import ElementTree as ET

import fitz
from PIL import Image

HERE=Path(__file__).resolve().parent
NS={'p':'http://schemas.openxmlformats.org/presentationml/2006/main','a':'http://schemas.openxmlformats.org/drawingml/2006/main','c':'http://schemas.openxmlformats.org/drawingml/2006/chart'}

def norm(t):
    return ' '.join(t.split())

def verify():
    script=(HERE.parent/'script.md').read_text(encoding='utf-8-sig').split('<!-- Timing generated -->')[0]
    sections=re.split(r'^## ',script,flags=re.M)[1:]
    intended=[]
    for n,section in enumerate(sections,1):
        head,body=section.split('\n',1);title=head.split(' | ',2)[2];count=int(re.search(r'\*Spoken words: (\d+)\.\*',body)[1]);body=re.sub(r'^\*Spoken words: \d+\.\*\s*','',body.strip())
        words=' '.join(t for t in body.splitlines() if not t.startswith('['));assert len(re.findall(r'\b\w+(?:[’\'-]\w+)*\b',words))==count
        speaker='Speaker A' if n<=6 else 'Speaker B'
        for step in body.split('[CLICK]'):
            intended.append((title,norm(speaker+' '+step)))
    assert len(intended)==17
    full=HERE/'ECE509_Final_Presentation.pptx'
    with ZipFile(full) as z, fitz.open(full.with_suffix('.pdf')) as pdf:
        assert len(pdf)==26 and z.testzip() is None
        names=z.namelist()
        assert sum(bool(re.fullmatch(r'ppt/charts/chart\d+.xml',p)) for p in names)==8
        assert sum(p.endswith('.xlsx') for p in names)==8
        for i,page in enumerate(pdf,1):
            note=ET.fromstring(z.read(f'ppt/notesSlides/notesSlide{i}.xml'))
            body=next(s for s in note.findall('.//p:sp',NS) if s.find(".//p:ph[@type='body']",NS) is not None)
            words=norm(' '.join(t.text or '' for t in body.findall('.//a:t',NS)))
            assert words.startswith(('Speaker A','Speaker B')) and '[CLICK]' not in words
            slide=ET.fromstring(z.read(f'ppt/slides/slide{i}.xml'));visible=norm(' '.join(t.text or '' for t in slide.findall('.//a:t',NS)))
            if i<=17:
                title, expected=intended[i-1];assert norm(title) in visible and expected==words, i
            if i==18:assert 'Silent closing slide' in words
            for block in page.get_text('dict')['blocks']:
                for ln in block.get('lines',[]):
                    for span in ln['spans']:
                        if not span['text'].strip(): continue
                        # PDF exporter rounds actual 16 pt by a hundredth of a point.
                        assert span['size']>=15.9,(i,span['text'],span['size'])
                        assert page.rect.contains(fitz.Rect(span['bbox'])),(i,span['text'])
            with Image.open(HERE/'preview'/f'slide-{i:02d}.png') as img:
                assert img.height==810 and img.width in (1440,1441)
        print('26 PDF pages and PNGs; 17 matched main notes; 8 native charts with workbooks; all vector text within pages and >=16 pt (export tolerance 0.1 pt).')

if __name__=='__main__':verify()

