"""Run inside disposable, offline AMD64 Ubuntu container; no benchmark labels here."""
import csv, datetime, gzip, json, os, shutil, subprocess as sp, sys, time, threading, concurrent.futures as cf, queue
from pathlib import Path
root=Path.cwd()
out=root/'out'
out.mkdir(exist_ok=True)
def interpret(rc,b):
    # Priority follows benchexec/tools/racerf.py, Apache-2.0, see docs.
    if rc==124:return 'timeout'
    if rc:return 'error_'+str(rc)
    if b'The result may be imprecise' in b:return 'unknown'
    if b'Data race (must)' in b:return 'race'
    if b'Data race (may)' in b:return 'unknown'
    if b'No data races found' in b:return 'safe'
    return 'error_output'
jobs=int(os.environ.get('JOBS','4'))
q=queue.Queue()
for i in range(jobs):
    p=root/('worker'+str(i));p.mkdir(exist_ok=True)
    for f in (root/'racerf').iterdir():
        if not (p/f.name).exists():(p/f.name).symlink_to(f)
    q.put(p)
if not Path('/tmp/_opam').exists():Path('/tmp/_opam').symlink_to(root/'racerf/_opam')
def run(pair):
    task,source=pair
    p=q.get()
    try:
        f=root/'src'/source
        # Per-worker input copies also isolate the wrapper's preprocessed files.
        shutil.copyfile(f,p/f.name)
        cmd=['python3','racerf-sv.py','-machdep','gcc_x86_32',f.name] if mode=='combined' else ['python3','../variant.py',mode,f.name]
        t=time.monotonic()
        proc=sp.run(['timeout','-k','20s','900s',*cmd],cwd=p,stdout=sp.PIPE,stderr=sp.STDOUT)
        dt=round(time.monotonic()-t,4)
        b=proc.stdout
        log=out/mode/(task+'.log.gz')
        log.parent.mkdir(parents=True,exist_ok=True)
        log.write_bytes(gzip.compress(b,compresslevel=3,mtime=0))
        if (p/'witness.graphml').exists() and mode=='combined':
            log.with_suffix('.witness.gz').write_bytes(gzip.compress((p/'witness.graphml').read_bytes(),mtime=0))
        return task,interpret(proc.returncode,b),proc.returncode,dt
    finally:q.put(p)
tasks=json.load(open('tasks.json'))
if os.environ.get('PILOT'):
    tasks=[r for r in tasks if r[0] in ['pthread/bigshot_p','pthread/bigshot_s','pthread/bigshot_s2','pthread-atomic/time_var_mutex','pthread-ext/09_fmaxsym-zero','pthread/butterfly']]
else:assert len(tasks)==1029
tasks.sort(key=lambda r:-(root/'src'/r[1]).stat().st_size)
for mode in sys.argv[1:]:
    assert mode in ('combined','under','over')
    print(datetime.datetime.now(datetime.timezone.utc),mode,'start',len(tasks),flush=True)
    with (out/(mode+'.csv')).open('w') as stream,cf.ThreadPoolExecutor(jobs) as ex:
        w=csv.writer(stream,lineterminator="\n");w.writerow(['task','prediction','rc','seconds'])
        futures=[ex.submit(run,r) for r in tasks]
        for i,f in enumerate(cf.as_completed(futures),1):
            result=f.result()
            w.writerow(result);stream.flush()
            if i%50==0 or len(tasks)<10:print(mode,i,result,flush=True)
    print(datetime.datetime.now(datetime.timezone.utc),mode,'done',flush=True)
