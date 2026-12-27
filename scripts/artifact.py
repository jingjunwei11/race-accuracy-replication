"""Cache, validate and load the original FaialAA image. Requires Docker and curl."""
from pathlib import Path
import sys,hashlib,subprocess as sp,time
cache=Path(__file__).resolve().parents[1]/'.cache'/'images'
SOURCES={
 'faial':('12666682','artifact-855.tar.gz',1676324409,'93dda4fb9f34b64c548cfee6f795c79e'),
}
def digest(file,algorithm):
    h=hashlib.new(algorithm)
    with file.open('rb') as f:
        for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
    return h.hexdigest()
def load(key):
    rid,name,size,md5=SOURCES[key]
    cache.mkdir(exist_ok=True,parents=True)
    file=cache/name
    url=f'https://zenodo.org/records/{rid}/files/{name}?download=1'
    for i in range(10):
        if file.is_file() and file.stat().st_size>=size:break
        rc=sp.run(['curl','-fsSL','--connect-timeout','40','--max-time','2100',
                   '--speed-time','120','--speed-limit','2048','-C','-',url,'-o',str(file)]).returncode
        if rc:time.sleep(5+5*i)
    if not file.is_file() or file.stat().st_size!=size or digest(file,'md5')!=md5:
        raise RuntimeError(f'Archive incomplete or corrupt: {file.name}. Check Zenodo metadata and the cache.')
    print('Author archive verified',name,md5,flush=True)
    image=file
    print('Image file',image.name,digest(image,'sha256'),flush=True)
    sp.run(['docker','load','-i',str(image)],check=True)
if __name__=='__main__':
    for name in sys.argv[1:]:load(name)
