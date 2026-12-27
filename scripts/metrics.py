"""Three outcomes and two truth classes. Each input contributes exactly once."""
import csv
from collections import Counter
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
ROOT=Path(__file__).resolve().parents[1]
C=ROOT/'configs'
L=ROOT/'logs'
R=ROOT/'results'
def read(p):
    with p.open(encoding="utf-8-sig",newline='') as f:return list(csv.DictReader(f))
def write(p,rows):
    rows=list(rows)
    if not rows:raise ValueError('No records: '+str(p))
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
def index(rows,key):
    by={r[key]:r for r in rows}
    assert len(by)==len(rows) and len(by)>0,('empty or duplicate',key)
    return by
def pct(a,b):
    return str((Decimal(100*a)/b).quantize(Decimal(".01"),rounding=ROUND_HALF_UP)) if b else 'NA'
def rates(tp,tn,fp,fn,up,un):
    positive=tp+fn+up
    negative=tn+fp+un
    n=positive+negative
    d=tp+tn+fp+fn
    assert min(tp,tn,fp,fn,up,un)>=0 and n>0
    return dict(n=n,positive=positive,negative=negative,tp=tp,tn=tn,fp=fp,fn=fn,
        unresolved_positive=up,unresolved_negative=un,unresolved=up+un,correct=tp+tn,decisions=d,
        accuracy=pct(tp+tn,n),coverage=pct(d,n),decided_accuracy=pct(tp+tn,d),
        precision=pct(tp,tp+fp),recall=pct(tp,positive),f1=pct(2*tp,2*tp+fp+fn+up),
        decided_recall=pct(tp,tp+fn),decided_f1=pct(2*tp,2*tp+fp+fn),
        fpr=pct(fp,negative),negative_hit_rate=pct(tn,negative))
def score(rows):
    assert rows
    c=Counter((r['label'],r['prediction']) for r in rows)
    assert all(a in ('safe','race') and b in ('race','safe','unknown') for a,b in c), c
    return rates(c['race','race'],c['safe','safe'],c['safe','race'],c['race','safe'],
                 c['race','unknown'],c['safe','unknown'])
def diff(a,b):
    if 'NA' in (a,b) or '' in (a,b):return 'NA'
    return str(abs(Decimal(str(a))-Decimal(str(b))))
def check():
    cases=[dict(label=a,prediction=b) for a in ('safe','race') for b in ('race','safe','unknown')]
    s=score(cases)
    assert [s[k] for k in ('accuracy','coverage','decided_accuracy','precision','recall','f1','decided_f1')]==['33.33','66.67','50.00','50.00','33.33','40.00','50.00']
    s=score([cases[-1]])
    assert s['accuracy']=='0.00' and s['decided_accuracy']==s['precision']=='NA' and s['fn']==0
    assert rates(98,674,4,0,137,116)['accuracy']=='75.02'
if __name__=='__main__':check();print('Metrics self-test passed')
