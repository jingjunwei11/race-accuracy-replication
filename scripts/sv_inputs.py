"""Freeze labels, and keep them separate from the bundle passed to the analyzer."""
from prepare_sv import *
import io,tarfile
def records(rows):
    out=[]
    for r in rows:
        k,v=r['id']
        p=SV/'sv-benchmarks/c'/k
        y=re.sub(r'(?m)#.*','',p.read_text())
        inp=re.search(r"input_files:\s*['\"]?([^ \n'\"]+)",y)[1]
        assert Path(inp).name==inp and inp.endswith(('.i','.c'))
        m=re.search(r'data_model:\s*(\w+)',y)[1]
        loc=re.search(r"no-data-race\.prp['\"]?\s+expected_verdict:\s*(false|true)",y)[1]
        assert loc==v and m=='ILP32',(k,m,loc,v)
        z=r['results'][0]
        out.append(dict(task=k[:-4],input=p.parent.name+'/'+inp,model=m,label='safe' if loc=='true' else 'race',
                        yaml_sha256=sha(p),input_sha256=sha(p.parent/inp),contest_category=z['category'],
                        contest_result=z['values'][0]['raw']))
    s=io.StringIO()
    w=csv.DictWriter(s,fieldnames=out[0],lineterminator='\n');w.writeheader();w.writerows(out)
    expected=ROOT/'configs'/'sv25.csv'
    if expected.exists():
        assert expected.read_bytes()==s.getvalue().encode(), 'Input or reference changed'
    else:expected.write_bytes(s.getvalue().encode())
    return out
def bundle(rows):
    with zipfile.ZipFile(SV/'racerf25.zip') as z, tarfile.open(SV/'run.tar','w') as t:
        for f in z.infolist():
            assert f.filename.startswith('racerf/') and '..' not in Path(f.filename).parts
            if f.is_dir(): continue
            a=tarfile.TarInfo(f.filename)
            a.mode=(f.external_attr>>16)&0o777 or 0o644
            if (f.external_attr>>16)&0o170000==0o120000:
                a.type=tarfile.SYMTYPE;a.linkname=z.read(f).decode()
            else:a.size=f.file_size
            t.addfile(a,z.open(f))
        pairs=[]
        for r in rows:
            t.add(SV/'sv-benchmarks/c'/r['input'],'src/'+r['input'])
            pairs.append((r['task'],r['input']))
        b=json.dumps(pairs).encode()
        a=tarfile.TarInfo('tasks.json');a.size=len(b);t.addfile(a,io.BytesIO(b))
        for name in ['run_racer.py','variant.py']:
            t.add(ROOT/'scripts'/name,name)
    print('Checked labels and hashes. Bundle for analysis includes source inputs only.')
if __name__=='__main__':bundle(records(setup()))
