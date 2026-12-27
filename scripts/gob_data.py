"""Goblint: separate no-data-race diagnostics from property-verification verdicts."""
from metrics import *
import re, gzip, hashlib
d=L/'goblint'
o=R/'goblint'
def validate():
    for row in read(d/'bench.csv'):
        p=d/'raw'/(row['mode']+'_'+row['task'].replace('/','_')+'.log.gz')
        command,b=gzip.decompress(p.read_bytes()).split(b'\n',1)
        assert command.startswith(b'timeout -k 5 300 ./goblint')
        assert hashlib.sha256(b).hexdigest()==row['stdout_sha256']
        v=re.findall(rb'^SV-COMP result: (\w+)',b,re.M)
        assert (v[-1].decode() if v else '')==row['verdict']
        assert int(b'[Warning][Race] Memory location' in b)==int(row['race_alarm'])
    print('Checked Goblint raw command records, log hashes, verdicts and alarms')
def goblint():
    cases=index(read(C/'aplas.csv'),'task')
    log=read(d/'bench.csv')
    m=index([r for r in log if r['mode']=='source'],'task')
    extra=index([r for r in log if r['mode']=='yaml_source'],'task')
    assert len(log)==102 and len(m)==90 and m.keys()==cases.keys()
    assert len(extra)==12 and extra.keys()=={t for t,i in cases.items() if i['source']!=i['yaml_source']}
    out=[];pairs=[]
    for t,a in cases.items():
        r=m[t]
        v=r['verdict'] if not int(r['rc']) else 'error'
        alarm=r['race_alarm']=='1' and not int(r['rc'])
        race=a['property']=='no-data-race'
        warn=('positive' if alarm else 'negative' if v=='true' else 'unknown') if race else 'NA'
        pred={'false':'positive','true':'negative'}.get(v,'unknown')
        out.append(dict(task=t,group=a['group'],property=a['property'],expected=a['expected'],
            label='negative' if a['expected']=='true' else 'positive',rc=r['rc'],verdict=v,diagnostic=warn,
            decision=pred))
        if t in extra:
            z=extra[t]
            pairs.append(dict(task=t,c=v,i=z['verdict'],c_alarm=r['race_alarm'],i_alarm=z['race_alarm'],
                same=int(r['rc']==z['rc']=='0' and v==z['verdict'] and r['race_alarm']==z['race_alarm'])))
    write(o/'cases.csv',out)
    write(o/'format_check.csv',pairs)
    def count(rows,key):
        c=Counter((r['label'],r[key])for r in rows)
        p,n,u='positive','negative','unknown'
        assert sum(c.values()) and all(a in (p,n) and b in (p,n,u) for a,b in c)
        return rates(c[p,p],c[n,n],c[n,p],c[p,n],c[p,u],c[n,u])
    scores=[];paper=[];by_group=[]
    # Appendix G, Tables 5 and 6. Published IDs are anonymous. Match group totals only.
    ref={('once','no-data-race'):(6,9),('barrier','no-data-race'):(5,7),
         ('creation','no-data-race'):(13,5),('descendant','no-data-race'):(12,6),
         ('once','unreach-call'):(5,8),('barrier','unreach-call'):(6,8)}
    for (g,p),(unknown,true) in ref.items():
        rows=[r for r in out if r['group']==g and r['property']==p]
        s=count(rows,'decision')
        assert (s['positive'],s['negative'])==(unknown,true)
        if p=='no-data-race':by_group.append(dict(group=g,**count(rows,'diagnostic')))
        for field,n,seen in [('true',true,sum(r['verdict']=='true' for r in rows)),
            ('unknown',unknown,sum(r['verdict']=='unknown' for r in rows)),('fp',0,s['fp']),('fn',0,s['fn'])]:
            paper.append(dict(group=g,property=p,metric=field,published=n,observed=seen,absolute_delta=abs(n-seen)))
    write(o/'tables3_5_6.csv',paper)
    write(o/'alarms_by_group.csv',by_group)
    for prop,field,meth in [('no-data-race','diagnostic','Goblint-alert'),('no-data-race','decision','Goblint-verdict'),
                            ('unreach-call','decision','Goblint-reachability')]:
        scores.append(dict(method=meth,scope=prop,**count([r for r in out if r['property']==prop],field)))
    return scores
if __name__=='__main__':validate()
