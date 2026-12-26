"""Collect every L03.32 target from the source edition and original reader analyses."""
import argparse
import sys
import json
import lzma
import csv
from pathlib import Path
from bisect import bisect_right
from collections import Counter

HERE=Path(__file__).resolve().parent
QUEUE='2be460cc02b504a5f625d628b845120f1e01f3a44c4d3bf903114a1172e5616e'


def collect(source,site,destination,prior,parent,second,third,fourth,fifth,sixth,seventh,eighth,ninth,tenth,eleventh,twelfth,thirteenth,fourteenth,fifteenth,sixteenth,seventeenth,eighteenth,nineteenth,twentieth,twentyfirst,twentysecond,twentythird,twentyfourth,twentyfifth,twentysixth,twentyseventh,twentyeighth,twentyninth,thirtieth):
    sys.path.insert(0,str(prior.resolve()))
    from compare import legacy,ARABIC,physical_lines,passages,read_csv,write_csv,sha,check,WORK,READER
    manifest=json.loads((prior/'checksums.json').read_bytes())
    for name in ['next-100.csv','hadith.json','decisions.jsonl','legacy-packs.csv','articles.csv.xz',
                 'comparison.csv.xz','rebuild.py','compare.py','blank-forms.csv.xz']:
        check(sha((prior/name).read_bytes())==manifest[name],f'L03.1 file changed {name}')
    check(manifest['next-100.csv']==QUEUE,'Different queue')
    import gzip
    check(sha((parent/'checksums.json').read_bytes())=='a9059255d2f6fdd5c8f7ad85ce67d6f3e653f8ad55b5bf74904b6125eae83804','L03.31 release changed')
    hashes=json.loads((parent/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz','lookup.json.gz'):
        check(sha((parent/name).read_bytes())==hashes[name],name)
    check(sha((second/'checksums.json').read_bytes())=='e182ea246906706adcd514a3b822d0d7fc6a890acec51d8b548c31f4a0b07873','L03.2 release changed')
    hashes2=json.loads((second/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((second/name).read_bytes())==hashes2[name],name)
    check(sha((third/'checksums.json').read_bytes())=='f2b2262715ea18f9fef7d83d4f50f588914e3dd1c6d224a740e0f4970fc9da31','L03.3 release changed')
    hashes3=json.loads((third/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((third/name).read_bytes())==hashes3[name],name)
    check(sha((fourth/'checksums.json').read_bytes())=='df2ff94f5ea913c7f7c48e0b86fc7ab2c3727237cbf93e1a826ac24d28b6444c','L03.4 release changed')
    hashes4=json.loads((fourth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((fourth/name).read_bytes())==hashes4[name],name)
    check(sha((fifth/'checksums.json').read_bytes())=='5d74419d8800485ac280afa66ae55a6dc59381189e67a115974ae6a790051ffb','L03.5 release changed')
    hashes5=json.loads((fifth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((fifth/name).read_bytes())==hashes5[name],name)
    check(sha((sixth/'checksums.json').read_bytes())=='e1f3160dff1718de72f4d6b77158fe3586744fccdfbad52fb4386c4349cfa51b','L03.6 release changed')
    hashes6=json.loads((sixth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((sixth/name).read_bytes())==hashes6[name],name)
    check(sha((seventh/'checksums.json').read_bytes())=='4420956fc2be0f1897a9e447bfe5935251b496e7b03eed1c651e91e16f93b89a','L03.7 release changed')
    hashes7=json.loads((seventh/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((seventh/name).read_bytes())==hashes7[name],name)
    check(sha((eighth/'checksums.json').read_bytes())=='65a3c62d31dec0d72a589573b0750a9b28dc2838f6bc94e7a557be1afac1da42','L03.8 release changed')
    hashes8=json.loads((eighth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((eighth/name).read_bytes())==hashes8[name],name)
    check(sha((ninth/'checksums.json').read_bytes())=='ec97324a86524fb9d17b9b37b9bbf280db7beed193efb346b749eed83cea0ab1','L03.9 release changed')
    hashes9=json.loads((ninth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((ninth/name).read_bytes())==hashes9[name],name)
    check(sha((tenth/'checksums.json').read_bytes())=='7251e761f7d8caa19d34d40bfddd602acc280e2d554b6c73c81770f37dfce909','L03.10 release changed')
    hashes10=json.loads((tenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((tenth/name).read_bytes())==hashes10[name],name)
    check(sha((eleventh/'checksums.json').read_bytes())=='1b554aaa03e76f0ab4e5883bab38b050d1dfc961b4b4bc65dbe033b43f77f156','L03.11 release changed')
    hashes11=json.loads((eleventh/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((eleventh/name).read_bytes())==hashes11[name],name)
    check(sha((twelfth/'checksums.json').read_bytes())=='8022403e22692267885dd4e28bf028fe9f7de74ec13a87ae906f4ee493335773','L03.12 release changed')
    hashes12=json.loads((twelfth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twelfth/name).read_bytes())==hashes12[name],name)
    check(sha((thirteenth/'checksums.json').read_bytes())=='a1559e27359f88228a52042f1a2af6e3f0cdce1349649a487d7ee306f61cf2ba','L03.13 release changed')
    hashes13=json.loads((thirteenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((thirteenth/name).read_bytes())==hashes13[name],name)
    check(sha((fourteenth/'checksums.json').read_bytes())=='eeb79fdb4ac9ca291fa97f0f02dc4cf73991a167dd1293b2b0beda49e91a8230','L03.14 release changed')
    hashes14=json.loads((fourteenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((fourteenth/name).read_bytes())==hashes14[name],name)
    check(sha((fifteenth/'checksums.json').read_bytes())=='1fb1c49e389825c282548994cbc880329480c0863bb9ee408c3797d07c752f08','L03.15 release changed')
    hashes15=json.loads((fifteenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((fifteenth/name).read_bytes())==hashes15[name],name)
    check(sha((sixteenth/'checksums.json').read_bytes())=='a2a3962bc09ae08b7d69005bb5631a4ac339f584c55ee62e0edea7854187d513','L03.16 release changed')
    hashes16=json.loads((sixteenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((sixteenth/name).read_bytes())==hashes16[name],name)
    check(sha((seventeenth/'checksums.json').read_bytes())=='736eb68fbc1154edd0f3d7e707d8c02f0a0a348d2ce276f8fe11b42a840f2f17','L03.17 release changed')
    hashes17=json.loads((seventeenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((seventeenth/name).read_bytes())==hashes17[name],name)
    check(sha((eighteenth/'checksums.json').read_bytes())=='752689b5c7fa388d1becbe83982571fdd952543f3bb4a888e0e537abcf74a465','L03.18 release changed')
    hashes18=json.loads((eighteenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((eighteenth/name).read_bytes())==hashes18[name],name)
    check(sha((nineteenth/'checksums.json').read_bytes())=='accc825dd716c51fbfc3deabd9beb1584551e9aa0ec7099db385f2e26e9be6cb','L03.19 release changed')
    hashes19=json.loads((nineteenth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((nineteenth/name).read_bytes())==hashes19[name],name)
    check(sha((twentieth/'checksums.json').read_bytes())=='ffd85e372304ec645e034a237732cc608480bed0bc7764de4fe25abb69d63fcd','L03.20 release changed')
    hashes20=json.loads((twentieth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentieth/name).read_bytes())==hashes20[name],name)
    check(sha((twentyfirst/'checksums.json').read_bytes())=='4dbaf56a91c017992750f8be7c0938cab7f3aae88d4fead48e969e4b1ff0183c','L03.21 release changed')
    hashes21=json.loads((twentyfirst/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentyfirst/name).read_bytes())==hashes21[name],name)
    check(sha((twentysecond/'checksums.json').read_bytes())=='3f41df21447d316fd9c9f7811593d3559883532473dab20eab908b56993fe0b0','L03.22 release changed')
    hashes22=json.loads((twentysecond/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentysecond/name).read_bytes())==hashes22[name],name)
    check(sha((twentythird/'checksums.json').read_bytes())=='f7a6fb65f3212d3cf41fc37b05575eca4e1150ba8eff357f3fcb836c1adbd040','L03.23 release changed')
    hashes23=json.loads((twentythird/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentythird/name).read_bytes())==hashes23[name],name)
    check(sha((twentyfourth/'checksums.json').read_bytes())=='e63c3eb9ed2448d1f399a80a590858851333cc3b7c0ebfc85c2bf1d396f4080a','L03.24 release changed')
    hashes24=json.loads((twentyfourth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentyfourth/name).read_bytes())==hashes24[name],name)
    check(sha((twentyfifth/'checksums.json').read_bytes())=='19ce46df0dc423b4a087864c6bbbd136222401ddc4e5c3e6be0b2a1fef1fd082','L03.25 release changed')
    hashes25=json.loads((twentyfifth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentyfifth/name).read_bytes())==hashes25[name],name)
    check(sha((twentysixth/'checksums.json').read_bytes())=='a0da234439d7c932b1b7bc71098764757de713794927417fd01370f9bc184a35','L03.26 release changed')
    hashes26=json.loads((twentysixth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentysixth/name).read_bytes())==hashes26[name],name)
    check(sha((twentyseventh/'checksums.json').read_bytes())=='bea281f951eb472ee77f2f37418d223eb7eee87fe629ef8c35c37afa0257a0ee','L03.27 release changed')
    hashes27=json.loads((twentyseventh/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentyseventh/name).read_bytes())==hashes27[name],name)
    check(sha((twentyeighth/'checksums.json').read_bytes())=='28d0dc5abdfedffba90b1941d39e37998ba906834fa83eafdc82316d00c2a657','L03.28 release changed')
    hashes28=json.loads((twentyeighth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentyeighth/name).read_bytes())==hashes28[name],name)
    check(sha((twentyninth/'checksums.json').read_bytes())=='b0d7a7749e22cdf2f68fd707e9005838cecab3a7632e15f7ac1a90512d40e9e1','L03.29 release changed')
    hashes29=json.loads((twentyninth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((twentyninth/name).read_bytes())==hashes29[name],name)
    check(sha((thirtieth/'checksums.json').read_bytes())=='71bd703ca38686627cb6a584e370eb77e007a8bb126f6014e95926b627fde4f8','L03.30 release changed')
    hashes30=json.loads((thirtieth/'checksums.json').read_bytes())
    for name in ('next-100.csv','reader.json.gz'):
        check(sha((thirtieth/name).read_bytes())==hashes30[name],name)
    ledger=json.loads(gzip.decompress((parent/'lookup.json.gz').read_bytes()))
    pending={r[0]:r for r in ledger['rows'] if not r[13]}
    new=list(read_csv(parent/'next-100.csv'))
    by_word={r['surface']:i for i,r in enumerate(read_csv(prior/'next-100.csv'),1)}
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(second/'next-100.csv'),101)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(third/'next-100.csv'),201)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(fourth/'next-100.csv'),301)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(fifth/'next-100.csv'),401)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(sixth/'next-100.csv'),501)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(seventh/'next-100.csv'),601)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(eighth/'next-100.csv'),701)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(ninth/'next-100.csv'),801)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(tenth/'next-100.csv'),901)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(eleventh/'next-100.csv'),1001)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twelfth/'next-100.csv'),1101)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(thirteenth/'next-100.csv'),1201)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(fourteenth/'next-100.csv'),1301)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(fifteenth/'next-100.csv'),1401)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(sixteenth/'next-100.csv'),1501)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(seventeenth/'next-100.csv'),1601)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(eighteenth/'next-100.csv'),1701)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(nineteenth/'next-100.csv'),1801)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentieth/'next-100.csv'),1901)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentyfirst/'next-100.csv'),2001)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentysecond/'next-100.csv'),2101)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentythird/'next-100.csv'),2201)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentyfourth/'next-100.csv'),2301)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentyfifth/'next-100.csv'),2401)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentysixth/'next-100.csv'),2501)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentyseventh/'next-100.csv'),2601)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentyeighth/'next-100.csv'),2701)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(twentyninth/'next-100.csv'),2801)})
    by_word.update({r['surface']:i for i,r in enumerate(read_csv(thirtieth/'next-100.csv'),2901)})
    by_word.update({r['surface']:i for i,r in enumerate(new,3001)})
    prior_groups={x[0]:x for x in ledger['summary']}
    check(len(by_word)==3100 and len(pending)==541,'Queue mismatch')
    excluded={n for n,*_ in json.loads((prior/'hadith.json').read_bytes())['examples']}
    excluded.update(json.loads(row)['ordinal'] for row in (prior/'decisions.jsonl').read_bytes().splitlines())
    excluded.update(r[0] for r in json.loads(gzip.decompress((second/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((third/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((fourth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((fifth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((sixth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((seventh/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((eighth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((ninth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((tenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((eleventh/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twelfth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((thirteenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((fourteenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((fifteenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((sixteenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((seventeenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((eighteenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((nineteenth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentieth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentyfirst/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentysecond/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentythird/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentyfourth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentyfifth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentysixth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentyseventh/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentyeighth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((twentyninth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in json.loads(gzip.decompress((thirtieth/'reader.json.gz').read_bytes()))['ids'] if r[2])
    excluded.update(r[0] for r in ledger['rows'] if r[13])
    check(len(excluded)==82876 and not excluded.intersection(pending),'Parent decisions')
    with lzma.open(prior/'articles.csv.xz','rt',encoding='utf-8-sig',newline='') as f:
        articles=list(csv.DictReader(f))
    starts=[int(r['line']) for r in articles]
    with lzma.open(prior/'comparison.csv.xz','rt',encoding='utf-8-sig',newline='') as f:
        parallels={int(r['ordinal']):r for r in csv.DictReader(f) if r['surface'] in by_word}
    table,ids,packs=legacy(site)
    check(packs==[[int(t['start']),int(t['end']),t['git_blob']] for t in read_csv(prior/'legacy-packs.csv')],'Original annotation packs changed')
    source_lines=physical_lines(source)
    parts=list(passages(source_lines))
    def headings(pos):
        # The reader omits heading lines, including any running text on them.
        if not 0<pos<len(parts):
            return ''
        return ' ⟡ '.join(str(n)+' '+source_lines[n].strip()
                         for n in range(parts[pos-1][0]+1,parts[pos][0])
                         if source_lines[n].lstrip().startswith('##'))
    def adjacent(pos,side):
        # Record neighbouring passages separately. Some boundaries start a new entry.
        if 0<=pos<len(parts):
            tokens=parts[pos][2].split()
            return ' '.join(tokens[-48:] if side<0 else tokens[:48])
        return ''
    n=0
    rows=[]
    counts=Counter()
    first={}
    for p,(i,page,body) in enumerate(parts):
        matches=list(ARABIC.finditer(body))
        words=[m.group() for m in matches]
        for j,w in enumerate(words):
            idx=n+j+1
            if w not in by_word or idx in excluded:
                continue
            rank=by_word[w]
            earlier=table[ids[idx-1]]
            status=earlier[3]
            check(not any(earlier[:3]+earlier[5:8]) and status==(prior_groups[rank][2] if rank<=3000 else new[rank-3001]['legacy_status']),f'Existing record at {idx}')
            k=bisect_right(starts,i)-1
            a=articles[k] if k>=0 and int(articles[k]['end_line'])>=i else None
            before=' '.join(words[max(0,j-8):j])
            after=' '.join(words[j+1:j+9])
            prev=' '.join(ARABIC.findall(parts[p-1][2])[-6:]) if not before and p else ''
            subsequent=' '.join(ARABIC.findall(parts[p+1][2])[:6]) if not after and p+1<len(parts) else ''
            # The reader sometimes omits the heading that immediately precedes a continuation.
            source_left=' '.join(ARABIC.findall(source_lines[i-1])[-8:]) if not before and i>1 else ''
            v=parallels.get(idx,{})
            token=WORK+f'.w{idx:08d}'
            url=READER+f'?work={WORK}&passage={p}&token={token}'
            width=72 if rank<=3000 else 28
            raw=body[matches[max(j-width,0)].start():matches[j].start()]+'‹'+w+'›'+body[matches[j].end():matches[min(j+width,len(words)-1)].end()]
            parent_reason=''
            if rank<=3000:
                check(idx in pending and pending[idx][1:5]==[rank,p,i,page] and pending[idx][7:9]==[before,after],f'Parent mismatch {idx}')
                parent_reason=pending[idx][14]
            rows.append([rank,idx,token,p,i,page,a['headword'] if a else '',a['line'] if a else '',w,status,
                         before,after,prev,subsequent,source_left,v.get('reference',''),url,raw,parent_reason,
                         adjacent(p-1,-1) if j<width else '',adjacent(p+1,1) if len(words)-j<=width+1 else '',
                         headings(p) if j<width else '',headings(p+1) if len(words)-j<=width+1 else ''])
            first.setdefault(w,idx)
            counts[w]+=1
        n+=len(words)
    check(n==2908903 and len(parts)==132076 and len(rows)==1241 and sum(1 for r in rows if r[1] in pending)==541,'Coverage mismatch')
    for t in new:
        w=t['surface']
        check(counts[w]==int(t['frequency']) and first[w]==int(t['first_ordinal']),w)
    destination.mkdir(parents=True,exist_ok=True)
    from evidence import extract
    extract(parts,destination)
    write_csv(destination/'contexts.csv',['rank','ordinal','token','passage','passage_line','page','article',
              'article_line','surface','prior_status','left','right','previous_if_initial','next_if_final',
              'preceding_source_line_end','parallel','reader','excerpt','parent_reason','prior_passage_end','following_passage_start','headings_before','headings_after'],rows)
    print('Checked 258 packs and both L03.32 queues, collected',len(rows),'positions,',sum(bool(r[15]) for r in rows),'parallel positions')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('source','site','destination'):
        parser.add_argument(name,type=Path)
    parser.add_argument('--prior',type=Path,default=HERE.parent/'L03.1')
    parser.add_argument('--parent',type=Path,default=HERE.parent/'L03.31')
    parser.add_argument('--second',type=Path,default=HERE.parent/'L03.2')
    parser.add_argument('--third',type=Path,default=HERE.parent/'L03.3')
    parser.add_argument('--fourth',type=Path,default=HERE.parent/'L03.4')
    parser.add_argument('--fifth',type=Path,default=HERE.parent/'L03.5')
    parser.add_argument('--sixth',type=Path,default=HERE.parent/'L03.6')
    parser.add_argument('--seventh',type=Path,default=HERE.parent/'L03.7')
    parser.add_argument('--eighth',type=Path,default=HERE.parent/'L03.8')
    parser.add_argument("--ninth",type=Path,default=HERE.parent/"L03.9")
    parser.add_argument("--tenth",type=Path,default=HERE.parent/"L03.10")
    parser.add_argument("--eleventh",type=Path,default=HERE.parent/"L03.11")
    parser.add_argument("--twelfth",type=Path,default=HERE.parent/"L03.12")
    parser.add_argument("--thirteenth",type=Path,default=HERE.parent/"L03.13")
    parser.add_argument("--fourteenth",type=Path,default=HERE.parent/"L03.14")
    parser.add_argument("--fifteenth",type=Path,default=HERE.parent/"L03.15")
    parser.add_argument("--sixteenth",type=Path,default=HERE.parent/"L03.16")
    parser.add_argument("--seventeenth",type=Path,default=HERE.parent/"L03.17")
    parser.add_argument("--eighteenth",type=Path,default=HERE.parent/"L03.18")
    parser.add_argument("--nineteenth",type=Path,default=HERE.parent/"L03.19")
    parser.add_argument("--twentieth",type=Path,default=HERE.parent/"L03.20")
    parser.add_argument("--twentyfirst",type=Path,default=HERE.parent/"L03.21")
    parser.add_argument("--twentysecond",type=Path,default=HERE.parent/"L03.22")
    parser.add_argument("--twentythird",type=Path,default=HERE.parent/"L03.23")
    parser.add_argument("--twentyfourth",type=Path,default=HERE.parent/"L03.24")
    parser.add_argument("--twentyfifth",type=Path,default=HERE.parent/"L03.25")
    parser.add_argument("--twentysixth",type=Path,default=HERE.parent/"L03.26")
    parser.add_argument("--twentyseventh",type=Path,default=HERE.parent/"L03.27")
    parser.add_argument("--twentyeighth",type=Path,default=HERE.parent/"L03.28")
    parser.add_argument("--twentyninth",type=Path,default=HERE.parent/"L03.29")
    parser.add_argument("--thirtieth",type=Path,default=HERE.parent/"L03.30")
    collect(**vars(parser.parse_args()))
