"""FaialAA raw JSON -> verdicts, separately collect the two nonbinary experiments."""
from metrics import *
import json,hashlib,re
GROUPS=('CIDI','CIDD','CDDI','CDDD')
def sha(b):return hashlib.sha256(b).hexdigest()
def aa_logs(d):
    for f in sorted(d.rglob('*.json')):
        b=f.read_bytes()
        r=json.loads(b)
        assert r['return_code']==0
        kernels=json.loads(r['stdout'])['kernels']
        assert kernels and all(t['status'] in ('racy','drf') for t in kernels)
        alarms=Counter(e['approx_analysis'] for t in kernels for e in t.get('errors',[]))
        assert set(alarms)<=set(GROUPS)
        assert bool(alarms)==any(t['status']=='racy' for t in kernels)
        yield dict(input=r['filename'],source_sha1=r['sha1'],rc=r['return_code'],log_sha256=sha(b),
                  status='T-R' if alarms['CIDI'] else 'P-R' if alarms else 'D',
                  **{k:alarms[k] for k in GROUPS})
def extract(d=L/'faial'):
    log=(d/'console.log').read_text()
    stages=re.split(r'(?m)^(pre-aa|post-aa|cav14-aa|pre-gv|cav14-fl)$',log)
    evidence=[]
    for tag,n in [('pre-aa',6),('post-aa',6),('cav14-aa',226)]:
        section=stages[stages.index(tag)+1]
        assert 'SKIP' not in section and section.count('  success: True,')==n
        evidence.append(f'{tag}: {n} new successful executions')
    assert log.count("data-dep '")==987 and 'not found!' not in log
    evidence.append('Approximation analysis: 987 source files (226 + 761)')
    stamps=[line for line in log.splitlines() if re.match('[A-Z][a-z]{2} .* UTC [0-9]{4}$',line)]
    evidence.extend(stamps)
    for folder in ('data/logs/pre-commit/aa','data/logs/post-commit/aa','data/logs/cav14/aa','data/results'):
        n=re.search(r'(?m)^'+re.escape(folder)+r'\n(\d+)$',log)
        assert n,folder
        evidence.extend([folder,n[1]])
    (d/'run.log').write_text('\n'.join(evidence)+'\n')
    for subset,n in [('pre-commit',6),('post-commit',6),('cav14',226)]:
        rows=list(aa_logs(d/subset))
        assert len(index(rows,'input'))==n
        write(d/(subset+'.csv'),rows)
    for subset,n in [('cav14-no-inv',226),('gh22',2544)]:
        rows=read(d/('results-'+subset+'-data-dep.csv'))
        assert len(rows)==n
        # The same file/kernel string can recur. Keep ALL rows in the emitted order.
        # Avoid exposing repository usernames or source paths.
        write(d/(subset+'-classes.csv'),[dict(row=i,key=sha((x['CUDA File']+'\0'+x['Kernel Name']).encode()),
            rc=x['Return Code'],kind=x['Approximation Analysis']) for i,x in enumerate(rows,1)])
def paired(d=L/'faial'):
    cases=read(C/'faial_pairs.csv')
    out=[]
    for tag in ('pre','post'):
        obs=index(read(d/(tag+'-commit.csv')),'input')
        assert set(obs)==set(index(cases,'input')) and len(obs)==6
        for case in cases:
            r=obs[case['input']]
            assert r['status'] in ('T-R','P-R','D')
            pred='safe' if r['status']=='D' else 'race'
            lab=case[tag+'_label']
            paper=case[tag+'_table3']
            token=('FAIL' if lab!=pred else r['status'])
            out.append(dict(kernel=case['kernel'],version=tag,project=case['project'],label=lab,
                prediction=pred,status=r['status'],paper=paper,observed=token,match=int(paper==token),
                true_alarms=int(r['CIDI']),potential=sum(int(r[k]) for k in GROUPS[1:])))
    return out
def auxiliary(d=L/'faial'):
    cav=read(d/'cav14.csv')
    assert len(index(cav,'input'))==226
    c=Counter(r['status'] for r in cav)
    assert set(c)<={'D','T-R','P-R'} and all(r['rc']=='0' for r in cav)
    sums={k:sum(int(r[k])for r in cav) for k in GROUPS}
    stats=dict(drf=c['D'],potential_only=c['P-R'],confirmed=c['T-R'],true_alarms=sums['CIDI'],
               potential_alarms=sum(sums[k] for k in GROUPS[1:]),coverage=pct(len(cav),226),timeouts=0,crashes=0)
    exp=dict(drf=212,potential_only=4,confirmed=10,true_alarms=18,potential_alarms=11,coverage='100.00',timeouts=0,crashes=0)
    write(R/'faial'/'table1.csv',[dict(metric=k,published=exp[k],observed=v,absolute_delta=diff(exp[k],v)) for k,v in stats.items()])
    write(R/'faial'/'table2.csv',[r for r in cav if r['status']=='T-R'])
    classes=[]
    for subset,n,ref in [('cav14-no-inv',226,('74.8','8.0','9.3','8.0')),('gh22',2544,('58.2','8.9','8.4','24.5'))]:
        rows=read(d/(subset+'-classes.csv'))
        assert len(index(rows,'row'))==n and all(x['rc']=='0' and x['kind'] in GROUPS for x in rows)
        for k,p in zip(GROUPS,ref):
            amount=sum(r['kind']==k for r in rows)
            v=f'{100*amount/n:.1f}'
            classes.append(dict(dataset=subset,kind=k,count=amount,n=n,published_pct=p,observed_pct=v,absolute_pp=diff(v,p)))
    for k,p in zip(GROUPS,['59.5','8.8','8.4','23.2']):
        amount=sum(x['count']for x in classes if x['kind']==k)
        v=f'{100*amount/2770:.1f}'
        classes.append(dict(dataset='all',kind=k,count=amount,n=2770,published_pct=p,observed_pct=v,absolute_pp=diff(v,p)))
    write(R/'faial'/'table4.csv',classes)
if __name__=='__main__':extract()
