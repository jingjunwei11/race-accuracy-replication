"""Prepare a pinned archive from author binaries + the initial public benchmark submissions."""
import io, re, subprocess, tarfile, zipfile, hashlib, sys
from metrics import *
D=ROOT/'.cache'/'gob'
commits={
    'pthread-once':'b728d86d3e3b810a6015ac3ddd001ddf32b3ba52',
    'pthread-barrier':'42df49aff4a73a2fa766508e2f7d16eaf75b7555',
    'pthread-locked-creation-race-challenges':'bb4423f67230fd237fcf8c50c9aac503b4bfc013'}
def fetch(name,*urls):
    p=D/name
    if p.exists():return p
    tmp=p.with_suffix('.part')
    for u in urls:
        if not subprocess.call(['curl','--fail','--location','--retry','2','--max-time','180','--silent','--show-error',u,'-o',str(tmp)]):
            tmp.replace(p)
            return p
    raise RuntimeError('Cannot retrieve '+name)
def sha(b):return hashlib.sha256(b).hexdigest()
def prepare(f):
    manifest=[]
    def put(name,data,x=False):
        assert not name.startswith('/') and '..' not in name.split('/')
        t=tarfile.TarInfo(name); t.size=len(data);t.mode=0o755 if x else 0o644
        f.addfile(t,io.BytesIO(data))
    z=fetch('goblint.zip','https://zenodo.org/records/24822513/files/goblint.zip?download=1')
    assert sha(z.read_bytes())=='39892b943677261a53fbd7af5fa1ec378b1ce43f31dd8418b0de3252a6bb4a79'
    with zipfile.ZipFile(z) as tool:
        for i in tool.infolist():
            if not i.is_dir():put(i.filename,tool.read(i),bool((i.external_attr>>16)&0o111))
    for name,rev in commits.items():
        p=fetch(name+'.tgz','https://gitlab.com/api/v4/projects/sosy-lab%2Fbenchmarking%2Fsv-benchmarks/repository/archive.tar.gz?sha='+rev+'&path=c/'+name)
        with tarfile.open(p) as archive:
            items={Path(i.name).name:archive.extractfile(i).read() for i in archive if i.isfile()}
        for y,b in sorted(items.items()):
            if not y.endswith('.yml'):continue
            s=b.decode()
            src=re.search(r"input_files:\s*'([^']+)'",s)[1]
            prop=re.search(r"property_file: .*/(.*)\.prp",s)[1]
            truth=re.search(r"expected_verdict:\s*(true|false)",s)[1]
            assert 'data_model: LP64' in s and prop in ('no-data-race','unreach-call')
            group=('once' if name=='pthread-once' else 'barrier' if name=='pthread-barrier'
                    else {'hb':'descendant','ctcs':'creation'}[y.split('-')[0]])
            # The paper uses .c in Tables 5-6 for barrier/no-data-race. Also replay YAML's .i.
            paper=src[:-2]+'.c' if group=='barrier' and prop=='no-data-race' else src
            for x in sorted({src,paper}):put('tests/'+name+'/'+x,items[x])
            manifest.append(dict(task=name+'/'+y[:-4],group=group,property=prop,expected=truth,
                       source=paper,yaml_source=src,sha256=sha(items[paper]),yaml_source_sha256=sha(items[src]),yaml_sha256=sha(b)))
    assert len(manifest)==90
    target=C/'aplas.csv'
    if sys.argv[1:]==['--init'] and not target.exists():write(target,manifest)
    assert manifest==read(target),'aplas.csv pin mismatch'
    put(target.name,target.read_bytes())
    put('run_gob.py',(ROOT/'scripts/run_gob.py').read_bytes())
    print('Verified 90 benchmark tasks')
if __name__=='__main__':
    D.mkdir(parents=True,exist_ok=True)
    with tarfile.open(D/'job.tar','w') as f:prepare(f)
