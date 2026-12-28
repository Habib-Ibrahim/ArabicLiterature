"""Verify the frozen release, check a full rebuild, or export its offline HTML."""
from publish import *
import base64

def page():
    raw=gzip.decompress((HERE/'lookup.json.gz.part01').read_bytes())
    template=(HERE/'template.html').read_text('utf8')
    check(template.count('__DATA__')==template.count('__CSV__')==1,'Template')
    data=raw.decode('utf8').replace('<',r'\u003c')
    csv64=base64.b64encode((HERE/'suspected.csv').read_bytes()).decode('ascii')
    return template.replace('__CSV__',csv64).replace('__DATA__',data).encode('utf8')

def verify(rebuilt=None,offline=None,site=None):
    pins=json.loads((HERE/'checksums.json').read_bytes())
    for name,value in pins.items():check(digest((HERE/name).read_bytes())==value,name)
    s=json.loads((HERE/'summary.json').read_bytes())
    panel=load(HERE/'reader.json.gz')
    data=json.loads(gzip.decompress((HERE/'lookup.json.gz.part01').read_bytes()))
    check(all(data[k]==v for k,v in panel.items()),'Panel')
    check(s['reader_sha256']==digest(encode(panel)) and s['lookup_sha256']==digest(encode(data)),'Reader hashes')
    table=gzrows(HERE/'reviewed.csv.gz')
    by={int(r['ordinal']):r for r in table}
    check(len(table)==len(by)==s['positions']==252 and list(by)==sorted(by),'Positions')
    check(s['methods']==Counter(r['tier']for r in table),'Breakdown')
    check(s['methods']==dict(five=18,related=10,letter=17,space=8,caution=13,contrast=186),'Categories')
    groups={item[0]:item for item in panel['summary']}
    check(len(groups)==s['forms']==227,'Ranks')
    check(len(panel['notes'])==len(panel['ids'])==len(data['rows'])==252,'Counts')
    for row,item,fields in zip(table,panel['ids'],data['rows'],strict=True):
        n,rank,v,rule=item
        check(row is by[n] and int(row['rank'])==rank and row['variant']==v and rule==row['rule'],n)
        check(all(str(t)==row[k]for k,t in zip(data['fields'],fields,strict=True)),n)
        check(groups[rank][1:3]==[row['surface'],row['prior_status']] and row['note']==panel['notes'][rule],n)
        check(row['excerpt'].count('‹'+row['surface']+'›')==1 and row['previous_note'],n)
        check(row['reader']==path_to(panel['work'],int(row['passage']),n),n)
        check(row['audit']==URL+'lisan-345.html?token='+str(n) and row['earlier_audit']==URL+'lisan-344.html?token='+str(n),n)
        if v:
            check(v==str(n) and row['tier']in ('five','related') and not row['compare'],n)
            check(panel['readings'][v]==[row[k] for k in ('surface','lemma','root_or_key','pos')],n)
            check(len({row[k].count('@')for k in ('lemma','root_or_key','pos')})==1,n)
        else:
            check(rule=='?'+str(n) and not any(row[k]for k in ('lemma','root_or_key','pos')),n)
    for k,index in groups.items():
        subset=[r for r in table if int(r['rank'])==k]
        count=sum(bool(t['variant'])for t in subset)
        check(index[3:]==[len(subset),count,len(subset)-count],k)
    check(Counter(t['surface']for t in table if t['tier']=='five')==dict(zip(MAIN,[4,4,4,3,3])),MAIN)
    expected={381379:'WAW@f3l05',381398:'WAW@f3l01',2710512:'WAW@f3l01',2533231:'FA@f3l01@DMT',
              2011735:'f3l01@DMT',1704735:'f3l4rad1@DMT',2081255:'f3l01pas'}
    for n,pos in expected.items():check(by[n]['pos']==pos,n)
    for n,value in [(1253232,'رضي'),(1093958,'بررة'),(1705383,'مذكور في'),(281925,'ثيابه'),(2485183,'لا تنكحن')]:
        check(not by[n]['variant'] and by[n]['compare']==value,n)
    accepted=[t for t in table if t['variant']]
    check(accepted==gzrows(HERE/'recovered.csv.gz') and len(accepted)==len(panel['readings'])==28,'Selections')
    check(read(HERE/'suspected.csv')==[t for t in table if t['tier'] in ('letter','space')],'Check list')
    raw=gzrows(HERE/'source-lines.csv.gz')
    for x,r in zip(raw,table,strict=True):
        i=int(x['offset'])
        check(x['ordinal']==r['ordinal'] and x['source_line']==r['source_line'] and x['raw'][i:i+len(r['surface'])]==r['surface'],r['ordinal'])
    for k,fn in [('comparisons','comparisons.csv.gz'),('evidence','evidence.csv')]:
        values=data[k]
        check(csvbytes(values)==(gzip.decompress((HERE/fn).read_bytes())if fn.endswith('.gz')else (HERE/fn).read_bytes()),fn)
        for t in values:
            check(t['ordinal']in by and '‹'+t['matched']+'›' in t['context'],t)
            check(t['reader']==path_to(panel['work'],t['passage'],t['other_ordinal']),t)
    checks={t['ordinal'] for t in data['comparisons']}
    check(len(checks)==s['comparison_positions']==228 and len(data['comparisons'])==262,'Matches')
    check(Counter(t['kind']for t in data['comparisons'])==s['comparisons'],'Match types')
    proposals={int(r['ordinal'])for r in accepted}
    check(len(checks&proposals)==4 and checks|proposals==set(by),'Overlap')
    check(len(data['evidence'])==92 and {t['ordinal']for t in data['evidence']}==proposals,'Anchors')
    active=gzrows(HERE/'active-holds.csv.gz')
    queue=gzrows(HERE/'next-queue.csv.gz')
    keys={int(t['ordinal'])for t in active}
    check(len(keys)==len(active)==s['remaining_blanks']==8640 and not keys&proposals,'Active holds')
    check(set(by)&keys==set(by)-proposals and sum('lisan-345.html?'in r['audit']for r in active)==224,'Active links')
    check(len(queue)==s['next_forms']==7333 and Counter(t['surface'] for t in active)=={t['surface']:int(t['frequency'])for t in queue},'Queue')
    check(sum(int(t['positions'])for t in read(HERE/'hold-groups.csv'))==len(active),'Groups')
    check([r['surface']for r in read(HERE/'next-100.csv')]==[r['surface']for r in queue[:100]],'Next 100')
    check(187222-len(keys)==s['original_gaps_proposed']==178582 and s['cumulative_selected']==178717,'Totals')
    if rebuilt:
        files={k for k in pins if k.endswith(('.csv','.csv.gz'))and k!='text-packs.csv'}|{'summary.json','reader.json.gz','lookup.json.gz.part01'}
        check({p.name for p in rebuilt.iterdir()if p.is_file()}==files,'Rebuilt files')
        for k in files:
            unpack=lambda d:gzip.decompress((d/k).read_bytes())if '.gz'in k else (d/k).read_bytes()
            check(unpack(HERE)==unpack(rebuilt),k)
    if site:
        check(page()==(site/'lisan-345.html').read_bytes(),'Published HTML')
        check(s['reader_sha256']in (site/'pages-analysis-panel.js').read_text('utf8'),'Reader integration')
        check('lisan-345.html'in (site/'dictionary.html').read_text('utf8'),'Dictionary')
    if offline:
        with offline.open('xb') as f:f.write(page())
    print('Verified 18 specified + 10 related, 224 open comparisons, 25 flags, 8,640 open positions overall.')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    for flag in ('rebuilt','offline','site'):args.add_argument('--'+flag,type=Path)
    verify(**vars(args.parse_args()))

