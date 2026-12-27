"""Serial runner within the disconnected container. Labels are not sent to Goblint."""
import csv, re, subprocess, hashlib, gzip, sys, shlex
from pathlib import Path
out=Path('out'); raw=out/'raw'
raw.mkdir(parents=True,exist_ok=True)
def trial(task,mode,args):
    argv=['timeout','-k','5','300','./goblint','--set','exp.architecture','64bit',*args]
    p=subprocess.run(argv,cwd='goblint',stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    b=p.stdout
    s=re.sub(r'\x1b\[[0-9;]*m','',b.decode(errors='replace'))
    with gzip.open(raw/(mode+'_'+task.replace('/','_')+'.log.gz'),'wb') as log:
        log.write((shlex.join(argv)+'\n').encode()+b)
    v=re.findall(r'^SV-COMP result: (\w+)',s,re.M)
    return dict(task=task,mode=mode,rc=p.returncode,
                verdict=v[-1] if v else '',race_alarm=int(bool(re.search(r'\[Warning\]\[Race\] Memory location',s))),
                assertion=int(bool(re.search(r'\[(?:Warning|Error)\]\[Assert\].*fail',s))),
                stdout_sha256=hashlib.sha256(b).hexdigest())
def run(name,gen):
    with (out/(name+'.csv')).open('w',newline='') as f:
        for i,r in enumerate(gen,1):
            if i==1:
                w=csv.DictWriter(f,fieldnames=r.keys(),lineterminator='\n')
                w.writeheader()
            w.writerow(r);f.flush()
            print(name,i,r['task'],r['mode'],r['rc'],r['verdict'],flush=True)
def benchmarks(pilot):
    seen=set()
    for t in csv.DictReader(open('aplas.csv')):
        key=t['group'],t['property'],t['expected']
        if pilot and key in seen:continue
        seen.add(key)
        for mode in ('source','yaml_source'):
            if mode=='yaml_source' and (pilot or t['source']==t['yaml_source']):continue
            f='../tests/'+t['task'].split('/')[0]+'/'+t[mode]
            yield trial(t['task'],mode,['--conf','conf/svcomp27/common.json','--conf','conf/svcomp27/level00.json',
                  '--set','ana.specification','smoketests/'+t['property']+'.prp',f])
if __name__=='__main__':
    pilot='pilot' in sys.argv
    run('bench',benchmarks(pilot))
