"""L03.26 token selections. Apply only to the complete, hash-checked contexts in publish.py."""
from pathlib import Path
from collections import defaultdict
import re

HERE=Path(__file__).resolve().parent
VOCAB={}
NOTES={}
REASONS={}
for line in (HERE/'vocabulary.txt').read_text('utf8').splitlines():
    k,w,l,r,p,note=line.split(' ',5)
    if k in VOCAB or len({len(a.split('@')) for a in (l,r,p)})!=1:
        raise ValueError(line)
    VOCAB[k]=(w,l,r,p)
    NOTES[k]=note
for line in (HERE/'holds.txt').read_text('utf8').splitlines():
    rank,reason=line.split(' ',1)
    REASONS['?'+rank]=reason

def classify(rows):
    by=defaultdict(list)
    for row in rows:
        by[int(row['rank'])].append(int(row['ordinal']))
    result={}
    for line in (HERE/'groups.txt').read_text('utf8').splitlines():
        rank,default,*spans=line.split()
        targets=by.pop(int(rank))
        if targets!=sorted(set(targets)):
            raise ValueError('Within-form order '+rank)
        choices={}
        for span in spans:
            key,s=span.split(':')
            for interval in s.split(','):
                a,*b=map(int,interval.split('-'))
                stop=b[0] if b else a
                if len(b)>1 or not 1<=a<=stop<=len(targets):
                    raise ValueError('Bad interval '+rank+' '+interval)
                for pos in range(a,stop+1):
                    if pos in choices:
                        raise ValueError('Overlap '+rank+' '+str(pos))
                    choices[pos]=key
        for j,ordinal in enumerate(targets,1):
            k=choices.get(j,default)
            if ordinal in result or (k!='?' and (k not in VOCAB or re.match(r'\d+',k)[0]!=rank)):
                raise ValueError(line)
            result[ordinal]=('','?'+rank) if k=='?' else (k,k)
    if by or len(result)!=len(rows):
        raise ValueError('Incomplete target set')
    return result
