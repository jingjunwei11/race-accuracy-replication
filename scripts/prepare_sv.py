"""Retrieve the complete SV-COMP'25 NoDataRace set and published raw table.
The fixed directory offset refers to Zenodo 15012096. ZipFile checks entry CRCs.
An optional manifest pins every actually used input; no source code is reproduced.
"""
from pathlib import Path
import hashlib, csv, json, zipfile, subprocess as sp, concurrent.futures as cf, re, os
ROOT=Path(__file__).resolve().parents[1]
CACHE=ROOT/'.cache'
SV=CACHE/'sv25'
DIR=1750812052
END=1783860616
URL='https://zenodo.org/records/15012096/files/svcomp25-sv-benchmarks.zip'
TABLE='https://sv-comp.sosy-lab.org/2025/results/results-verified/racerf.2024-12-17_18-36-24.results.SV-COMP25_no-data-race.NoDataRace-Main.xml.bz2.fixed.xml.bz2.table.html'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def fetch(url,p,bounds=None,md5=None):
    p.parent.mkdir(exist_ok=True,parents=True)
    def valid(q):
        return (q.is_file() and q.stat().st_size>0 and (not bounds or q.stat().st_size==bounds[1]-bounds[0])
                and (not md5 or hashlib.md5(q.read_bytes()).hexdigest()==md5))
    if valid(p):return
    tmp=p.with_suffix(p.suffix+'.part')
    extra=[]
    if bounds:
        start,end=bounds
        extra=['-r',f'{start}-{end-1}']
        url+=f'?download=1&slice={start}'
    sp.run(['curl','--retry','4','--connect-timeout','35','--max-time','1200','-fsSL',*extra,url,'-o',str(tmp)],check=True)
    if not valid(tmp):raise ValueError('Check failed: '+str(tmp))
    tmp.replace(p)
def setup():
    SV.mkdir(exist_ok=True,parents=True)
    table=SV/'orig-racerf.html'
    fetch(TABLE,table)
    content=table.read_text()
    rows=json.JSONDecoder().raw_decode(content[content.index('"rows": [{"href":')+8:])[0]
    data={r['id'][0]:r['id'][1] for r in rows}
    assert len(rows)==len(data)==1029 and list(data.values()).count('true')==794
    assert all(len(Path(t).parts)==2 and '..' not in t and not t.startswith('/') for t in data)
    folders={t.split('/')[0] for t in data}
    catalog=SV/'svdir.bin'
    fetch(URL,catalog,(DIR,END))
    with zipfile.ZipFile(catalog) as z:
        files=[x for x in z.infolist() if x.filename.startswith('sv-benchmarks/c/') and len(x.filename.split('/'))>=4 and x.filename.split('/')[2] in folders and not x.is_dir()]
    intervals=[]
    for x in sorted(files,key=lambda x:x.header_offset):
        a=x.header_offset+DIR
        b=min(DIR,a+x.compress_size+1024+len(x.filename.encode()))
        if not intervals or a-intervals[-1][1]>500000:
            intervals.append([a,b])
        else:intervals[-1][1]=max(intervals[-1][1],b)
    def fragment(ab):
        a,b=ab
        p=SV/f'{a}.bin'
        fetch(URL,p,ab)
        return a,p
    sparse=SV/'sv-sparse.zip'
    with cf.ThreadPoolExecutor(3) as ex, sparse.open('wb') as out:
        out.seek(DIR);out.write(catalog.read_bytes())
        for a,p in ex.map(fragment,intervals):
            out.seek(a);out.write(p.read_bytes())
    with zipfile.ZipFile(sparse) as z:
        for x in files:
            p=SV/x.filename
            assert SV.resolve() in p.resolve().parents
            p.parent.mkdir(exist_ok=True,parents=True)
            p.write_bytes(z.read(x.filename))
    print(len(data),'tasks',len(folders),'directories',len(files),'files checked')
    fetch('https://zenodo.org/records/14507645/files/racerf.zip',SV/'racerf25.zip',md5='450e0adc22bb60ede523d83d53286f82')
    return rows
if __name__=='__main__': setup()
