"""Extract the limited public log fields from the private, full analyzer transcripts."""
import gzip,hashlib,sys
from metrics import *
def digest(b):return hashlib.sha256(b).hexdigest()
def racer():
    d=L/'racerf'
    for mode in ('combined','under','over'):
        source=index(read(d/(mode+'.csv')),'task')
        assert len(source)==1029
        signals=[]
        for t,r in sorted(source.items()):
            log=gzip.decompress((d/mode/(t+'.log.gz')).read_bytes())
            signals.append(dict(task=t,imprecise=int(b'The result may be imprecise' in log),
              must=int(b'Data race (must)' in log),may=int(b'Data race (may)' in log),
              no_races=int(b'No data races found' in log),
              waiting=int(b'active waiting' in log.lower()),log_sha256=digest(log)))
        write(d/(mode+'_signals.csv'),signals)
if __name__=='__main__':
    for name in (sys.argv[1:] or ['racer']):{'racer':racer}[name]()
