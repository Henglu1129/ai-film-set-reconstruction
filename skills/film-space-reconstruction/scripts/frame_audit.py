"""Read-only validation of Blender PNG sequences. Prints JSON. No repair or deletion."""
import argparse, hashlib, json, struct, sys, zlib
from pathlib import Path

def inspect(path,expected,depth):
    # CRC and deflate stream integrity, standard non-interlaced RGB / RGBA.
    with path.open('rb') as fp:
        if fp.read(8)!=b'\x89PNG\r\n\x1a\n':raise ValueError('signature')
        h=hashlib.sha256()
        spec=None
        dec=zlib.decompressobj()
        data_count=0
        while True:
            size,tag=struct.unpack('>I4s',fp.read(8))
            if size>128*1024**2:raise ValueError('oversized chunk')
            buf=fp.read(size)
            crc,=struct.unpack('>I',fp.read(4))
            if len(buf)!=size or zlib.crc32(buf,zlib.crc32(tag))!=crc:raise ValueError('CRC')
            if tag==b'IHDR':
                if spec:raise ValueError('duplicate IHDR')
                w,ht,bits,mode,c,f,i=struct.unpack('>IIBBBBB',buf)
                if (w,ht)!=expected or (depth and depth!=bits):raise ValueError('dimensions or depth')
                if mode not in (2,6) or bits not in (8,16) or (c,f,i)!=(0,0,0):raise ValueError('unsupported PNG')
                spec=[w,ht,bits,mode]
                total=ht*(1+w*(3 if mode==2 else 4)*(bits//8))
                h.update(buf)
            elif not spec:raise ValueError('missing IHDR')
            elif tag==b'IDAT':
                raw=dec.decompress(buf,total-data_count+1)
                data_count+=len(raw)
                if data_count>total or dec.unconsumed_tail or dec.unused_data:raise ValueError('deflate size')
                h.update(raw)
            elif tag==b'IEND':
                if size or not dec.eof or data_count!=total or fp.read(1):raise ValueError('incomplete PNG')
                return spec,h.hexdigest()

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('directory',type=Path)
    p.add_argument('--range',nargs=2,type=int,required=True,metavar=('FIRST','LAST'))
    p.add_argument('--size',nargs=2,type=int,required=True)
    p.add_argument('--depth',type=int,choices=(8,16))
    p.add_argument('--digits',type=int,default=4)
    p.add_argument('--prefix',default='')
    a=p.parse_args()
    lo,hi=a.range
    if not a.directory.is_dir() or lo<0 or hi<lo or not 1<=a.digits<=12 or min(a.size)<1 or max(a.size)>32768 or Path(a.prefix).name!=a.prefix:
        p.error('Invalid directory, frame range, dimensions or filename prefix')
    missing=[];bad={};dups=[];valid=0;last=None;formats=set()
    for n in range(lo,hi+1):
        path=a.directory/(a.prefix+str(n).zfill(a.digits)+'.png')
        if not path.is_file():
            missing.append(n);last=None;continue
        try:
            spec,signature=inspect(path,tuple(a.size),a.depth)
        except (OSError,ValueError,struct.error,zlib.error) as err:
            bad[n]=str(err);last=None;continue
        valid+=1
        formats.add(tuple(spec))
        if last==signature:dups.append(n)
        last=signature
    print(json.dumps(dict(valid=valid,expected=hi-lo+1,missing=missing,invalid=bad,formats=sorted(formats),
        duplicate_candidates=dups,recheck=sorted(missing+list(bad))),ensure_ascii=False))
    return 1 if missing or bad or len(formats)>1 else 0
if __name__=='__main__':sys.exit(main())
