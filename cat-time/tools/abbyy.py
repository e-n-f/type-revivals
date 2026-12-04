"""The Internet Archive's OCR of the MUNIX manuals (ABBYY FineReader XML) -> per page, the lines of characters with
their boxes:  page: list of lines; line: dict(baseline, chars=[dict(c,l,t,r,b,conf,word,italic,bold,fs)])
    python3 tools/abbyy.py      -> build/ia/<volume>.lines.pkl (downloads the OCR, 35 MB)"""
import gzip, os, pickle, subprocess, sys, xml.etree.ElementTree as ET
from paths import IA, VOLUMES
NS='{http://www.abbyy.com/FineReader_xml/FineReader10-schema-v1.xml}'
def parse(path):
    pages=[]; cur=None
    for ev,el in ET.iterparse(gzip.open(path),events=('start','end')):
        tag=el.tag[len(NS):]
        if ev=='start' and tag=='page': cur=[]
        elif ev=='end' and tag=='line':
            chars=[]; w=-1
            for fm in el.iter(NS+'formatting'):
                it=fm.get('italic')=='1'; bd=fm.get('bold')=='1'; fs=float(fm.get('fs','0'))
                for cp in fm.iter(NS+'charParams'):
                    t=cp.text or ''
                    if cp.get('wordFirst')=='1' or not chars: w+=1
                    if t.strip()=='' : w+=1; continue
                    chars.append(dict(c=t,l=int(cp.get('l')),t=int(cp.get('t')),r=int(cp.get('r')),b=int(cp.get('b')),
                                      conf=int(cp.get('charConfidence','0')),word=w,italic=it,bold=bd,fs=fs,
                                      dic=cp.get('wordFromDictionary')=='1'))
            cur.append(dict(baseline=int(el.get('baseline')),l=int(el.get('l')),t=int(el.get('t')),r=int(el.get('r')),b=int(el.get('b')),chars=chars))
            el.clear()
        elif ev=='end' and tag=='page':
            pages.append(cur); el.clear()
    return pages
if __name__=='__main__':
    for v in sys.argv[1:] or VOLUMES:
        gz=os.path.join(IA,f'{v}.abbyy.gz')
        if not os.path.exists(gz):
            subprocess.run(['curl','-sSLf','-o',gz,f'https://archive.org/download/h42_PCS_MUNIX_{v}/PCS_MUNIX_{v}_abbyy.gz'],check=True)
        P=parse(gz); pickle.dump(P,open(os.path.join(IA,f'{v}.lines.pkl'),'wb'))
        n=sum(len(l['chars']) for p in P for l in p)
        print(v,len(P),'pages',n,'chars', 'italic',sum(c['italic'] for p in P for l in p for c in l['chars']),'bold',sum(c['bold'] for p in P for l in p for c in l['chars']))
