"""Offline recomputation. Original reference columns are never used as predictions."""
import sys
from collections import defaultdict
from metrics import *
from gob_data import goblint
from audit import report
from faial_data import paired,auxiliary
def measure(tool,task,rows):
    return dict(method=tool,scope=task,**score(rows))
def reference(ref):
    p,n,tp,tn,fp,fn=map(int,(ref[k] for k in ('positive','negative','tp','tn','fp','fn')))
    result=rates(tp,tn,fp,fn,p-tp-fn,n-tn-fp)
    assert result['unresolved']==int(ref['unknown']) and result['n']==int(ref['N'])
    return result
def delta(k,v,p):
    return dict(metric=k,published=p,observed=v,absolute_delta=diff(v,p),match=int(Decimal(str(p))==Decimal(str(v))) if 'NA' not in (p,v) else 'NA')
def compare(rows):
    pairs=index(rows,'method')
    out=[]
    for ref in read(C/'published.csv'):
        name=ref['method']
        if name not in pairs:continue
        for k,v in reference(ref).items():
            row=delta(k,pairs[name][k],v)
            out.append(dict(method=name,**row))
    write(R/'comparison.csv',out)
def groups(rows):
    cats=defaultdict(list)
    for r in rows:cats[r['category']].append(r)
    return {k:score(v)for k,v in sorted(cats.items())}
def faial():
    data=paired()
    write(R/'faial'/'table3.csv',data)
    auxiliary()
    certain=[dict(r,prediction='unknown') if r['status']=='P-R' else r for r in data]
    return [measure('FaialAA-alert','6 paired versions x 2',data),
            measure('FaialAA-definite','sensitivity: P-R abstains',certain)]
def racer():
    folder=L/'racerf'
    sv=index(read(C/'sv25.csv'),'task')
    assert len(sv)==1029 and Counter(r['label'] for r in sv.values())=={'race':235,'safe':794}
    methods={};summary=[]
    for mode,name in [('combined','RacerF'),('under','RacerF-under'),('over','RacerF-over')]:
        raw=index(read(folder/(mode+'.csv')),'task')
        signals=index(read(folder/(mode+'_signals.csv')),'task')
        assert raw.keys()==signals.keys()==sv.keys()
        obs={}
        for t,info in sorted(sv.items()):
            row=raw[t];sig=signals[t];rc=int(row['rc'])
            flag=('timeout' if rc==124 else 'error_'+str(rc) if rc else
                'unknown' if int(sig['imprecise']) else 'race' if int(sig['must']) else
                'unknown' if int(sig['may']) else 'safe' if int(sig['no_races']) else 'error_output')
            assert flag==row['prediction']
            pred=flag if flag in ('safe','race') else 'unknown'
            ref={'true':'safe','false(no-data-race)':'race'}.get(info['contest_result'],'unknown')
            obs[t]=dict(task=t,category=t.split('/')[0],label=info['label'],prediction=pred,
                        raw=flag,seconds=row['seconds'],contest_combined=ref)
        methods[mode]=obs
        rows=list(obs.values())
        write(R/'racerf'/(mode+'.csv'),rows)
        write(R/'racerf'/(mode+'_by_group.csv'),[dict(category=k,**v) for k,v in groups(rows).items()])
        summary.append(measure(name,'NoDataRace-Main 2025 (paper roster)',rows))
    merged=[]
    for t in sorted(sv):
        c,u,o=[methods[k][t]['prediction'] for k in ('combined','under','over')]
        a=methods['combined'][t]['contest_combined']
        merged.append(dict(task=t,label=sv[t]['label'],combined=c,under=u,over=o,contest_combined=a,
                      vs_official=int(c!=a),different_under=int(c!=u),different_over=int(c!=o),either=int(c!=u or c!=o)))
    write(R/'racerf'/'paired.csv',merged)
    counts=Counter(r['raw']for r in methods['combined'].values())
    tally=Counter((r['combined'],r['under'],r['over'])for r in merged)
    write(R/'racerf'/'pattern_counts.csv',[dict(combined=k[0],under=k[1],over=k[2],cases=v) for k,v in sorted(tally.items())])
    flags=read(folder/'combined_signals.csv')
    waiting=sum(int(r['waiting']) for r in flags if methods['combined'][r['task']]['raw']=='unknown')
    study=[delta('any single strategy vs combined (union)',sum(r['either']for r in merged),11),
           delta('unresolved',summary[0]['unresolved'],253),delta('exit 1',counts['error_1'],17),
           delta('exit 10',counts['error_10'],3),delta('exit 11',counts['error_11'],57),
           delta('unknown with rc=0',counts['unknown'],176),
           delta('active waiting',waiting,20),delta('other inconclusive',counts['unknown']-waiting,156)]
    write(R/'racerf'/'comparison.csv',study)
    return summary
def main(tasks):
    check()
    summary=[]
    for name in tasks:
        result={'racer':racer,'faial':faial,'goblint':goblint}[name]()
        for r in result:print(r['method'],r['correct'],'/',r['n'],'=',r['accuracy'],'%, coverage',r['coverage'],'%, unresolved',r['unresolved'])
        write(R/('racerf' if name=='racer' else name)/'metrics.csv',result)
        summary.extend(result)
    if set(tasks)=={'faial','racer','goblint'}:
        write(R/'summary.csv',summary)
        compare(summary)
        report()
if __name__=='__main__':main(sys.argv[1:] or ['faial','racer','goblint'])
