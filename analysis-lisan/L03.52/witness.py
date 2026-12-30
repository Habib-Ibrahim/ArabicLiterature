"""Compare every text volume against the complete OpenITI source and token sequence."""
from collect import *
def verify(history,source,packs):
    pins=HERE/'text-packs.csv'
    sys.path.insert(0,str((history/'L03.1').resolve()))
    from compare import physical_lines,passages,ARABIC
    n=p=0
    hashes=['start,git_blob']
    for p,(i,page,txt) in enumerate(passages(physical_lines(source))):
        if p%32==0:
            raw=(packs/f'{p}.json.gz').read_bytes()
            hashes.append(f'{p},'+hashlib.sha1(f'blob {len(raw)}\0'.encode()+raw).hexdigest())
            data=json.loads(gzip.decompress(raw))
            check(len(data)==min(32,132076-p),p)
        rec=data[p%32]
        check(rec['passage']['index']==p and rec['passage']['source_line']==i and rec['passage']['text']==txt,p)
        words=ARABIC.findall(txt)
        check(rec['tokens']==[[n+j+1,w] for j,w in enumerate(words)],p)
        n+=len(words)
    check(n==2908903 and p==132075,(n,p))
    print(len(hashes)-1,'text packs',p+1,'passages',n,'tokens')
    return ('\n'.join(hashes)+'\n').encode()
if __name__=='__main__':
    check(verify(*map(Path,sys.argv[1:]))==(HERE/'text-packs.csv').read_bytes(),'Text pack pins')
