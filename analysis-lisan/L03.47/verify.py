"""Verify the frozen release, check a full rebuild, or export its offline HTML."""
from publish import *
import base64

def page(embedded=False):
    raw=gzip.decompress((HERE/'lookup.json.gz.part01').read_bytes())
    template=(HERE/'template.html').read_text('utf8')
    check(template.count('__DATA__')==template.count('__CSV__')==1,'Template')
    data=raw.decode('utf8').replace('<',r'\u003c')
    csv64=base64.b64encode((HERE/'collation.csv').read_bytes()).decode('ascii')
    check(template.count('__IMAGES__')==1,'Inline images')
    pictures={}
    if embedded:
        for t in tsv('collation.tsv'):
            if t['crop_file']:
                picture=(HERE/t['crop_file']).read_bytes()
                check(digest(picture)==t['crop_sha256'],t['ordinal'])
                pictures[t['ordinal']]='data:image/png;base64,'+base64.b64encode(picture).decode('ascii')
    return template.replace('__IMAGES__',json.dumps(pictures)).replace('__CSV__',csv64).replace('__DATA__',data).encode('utf8')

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
    check(len(table)==len(by)==s['positions']==227 and list(by)==sorted(by),'Positions')
    check(s['methods']==Counter(r['tier']for r in table),'Breakdown')
    check(s['methods']==dict(priority=168,print=59),'Categories')
    groups={item[0]:item for item in panel['summary']}
    check(len(groups)==s['forms']==159,'Ranks')
    check(len(panel['notes'])==len(panel['ids'])==len(data['rows'])==227,'Counts')
    for row,item,fields in zip(table,panel['ids'],data['rows'],strict=True):
        n,rank,v,rule=item
        check(row is by[n] and int(row['rank'])==rank and row['variant']==v and rule==row['rule'],n)
        check(all(str(t)==row[k]for k,t in zip(data['fields'],fields,strict=True)),n)
        check(groups[rank][1:3]==[row['surface'],row['prior_status']] and row['note']==panel['notes'][rule],n)
        check(row['excerpt'].count('‹'+row['surface']+'›')==1 and row['previous_note'],n)
        check(row['reader']==path_to(panel['work'],int(row['passage']),n),n)
        check(row['audit']==URL+'lisan-347.html?token='+str(n) and row['earlier_audit']==URL+('lisan-344' if row['tier']=='priority'else 'lisan-346')+'.html?token='+str(n),n)
        if v:
            check(v==str(n) and row['tier']=='priority' and not row['target_scan'],n)
            check(panel['readings'][v]==[row[k] for k in ('surface','lemma','root_or_key','pos')],n)
            check(len({row[k].count('@')for k in ('lemma','root_or_key','pos')})==1,n)
        else:
            check(rule=='?'+str(n) and not any(row[k]for k in ('lemma','root_or_key','pos')),n)
    for k,index in groups.items():
        subset=[r for r in table if int(r['rank'])==k]
        count=sum(bool(t['variant'])for t in subset)
        check(index[3:]==[len(subset),count,len(subset)-count],k)
    for n,pos in {2094339:'lamibt@f3l01@DMT',1110819:'WAW@noun',1110820:'WAW@ismprs',1111022:'WAW@ismtrb',1409701:'WAW@f3l01pas',1409702:'WAW@f3l02pas',1409703:'WAW@f3l01',2690366:'WAW@hrfgrr@noun@DMT'}.items():check(by[n]['pos']==pos,n)
    for n,w in [(1248570,'الخلة'),(522868,'مظؤه'),(1766854,''),(1441196,'الصعلوك')]:
        check(not by[n]['variant'] and by[n]['print_reading']==w,n)
    accepted=[t for t in table if t['variant']]
    check(accepted==gzrows(HERE/'recovered.csv.gz') and len(accepted)==len(panel['readings'])==s['provisional']==140,'Selections')
    raw=gzrows(HERE/'source-lines.csv.gz')
    for x,r in zip(raw,table,strict=True):
        i=int(x['offset'])
        check(x['ordinal']==r['ordinal'] and x['source_line']==r['source_line'] and x['raw'][i:i+len(r['surface'])]==r['surface'],r['ordinal'])
    for k,fn in [('comparisons','comparisons.csv.gz')]:
        values=data[k]
        check(csvbytes(values)==(gzip.decompress((HERE/fn).read_bytes())if fn.endswith('.gz')else (HERE/fn).read_bytes()),fn)
        for t in values:
            check(t['ordinal']in by and '‹'+t['matched']+'›' in t['context'],t)
            check(t['reader']==path_to(panel['work'],t['passage'],t['other_ordinal']),t)
    checks={t['ordinal'] for t in data['comparisons']}
    check(len(checks)==s['comparison_positions']==59 and len(data['comparisons'])==78,'Matches')
    check(Counter(t['kind']for t in data['comparisons'])==s['comparisons'],'Match types')
    proposals={int(r['ordinal'])for r in accepted}
    top={n for n,r in by.items()if r['queue_rank']}
    check(checks&top==set(s['overlap'])==set() and checks|top==set(by),'Overlap')
    check(len(top)==s['priority_positions']==168 and len(top&proposals)==s['priority_provisional']==140,'Priority')
    check(len({by[n]['surface']for n in top})==100 and gzrows(HERE/'priority.csv.gz')==[t for t in table if t['queue_rank']],'Priority forms')
    open_rows=gzrows(HERE/'held.csv.gz')
    check(len(open_rows)==s['held']==87 and open_rows==[t for t in table if not t['variant']],'Open items')
    photos=read(HERE/'collation.csv')
    check(len(photos)==59 and photos==[t for t in table if t['tier']=='print'],'Collation')
    scanned=[t for t in photos if t['scan']]
    check(len(scanned)==len({t['scan']for t in scanned})==s['printed']==s['printed_pages']==s['line_images']==58,'Pages')
    check(Counter(t['assessment']for t in photos)==s['printing']==dict(retained=39,different=12,third=1,faint=6,missing=1),'Readings')
    for f,group in [('differences',('different','third')),('uncertain',('faint','missing')),('retained',('retained',))]:
        check(read(HERE/(f+'.csv'))==[r for r in photos if r['assessment']in group],f)
    check({n for n in pins if n.startswith('lines/')}=={t['crop_file']for t in scanned},'Line files')
    for t,src in zip(photos,tsv('collation.tsv'),strict=True):
        check(all(t[k]==src[k] for k in ('ordinal','surface','scan','crop_file','print_reading','assessment')),t['ordinal'])
        if t['scan']:
            check(t['line_image']==URL+'analysis-lisan/L03.47/'+t['crop_file'] and pins[t['crop_file']]==src['crop_sha256'],t['ordinal'])
        else:check(t['ordinal']=='1766854' and t['target_scan'] and not t['line_image'] and not t['print_reading'],'Missing page')
        vol=int(t['volume'])
        check((t['scan']or t['target_scan'])==f"https://archive.org/details/FP10576/{vol:02}_{10575+vol}/page/n{int(t['page_end'])-1}/mode/1up",t['ordinal'])
    check(all(any(r['surface']==k for r in table)for k in data['main']),'Shortcuts')
    active=gzrows(HERE/'active-holds.csv.gz')
    queue=gzrows(HERE/'next-queue.csv.gz')
    keys={int(t['ordinal'])for t in active}
    check(len(keys)==len(active)==s['remaining_blanks']==8295 and not keys&proposals,'Active holds')
    check(set(by)&keys==set(by)-proposals and sum('lisan-347.html?'in r['audit']for r in active)==87,'Active links')
    check(len(queue)==s['next_forms']==7113 and Counter(t['surface'] for t in active)=={t['surface']:int(t['frequency'])for t in queue},'Queue')
    check(sum(int(t['positions'])for t in read(HERE/'hold-groups.csv'))==len(active),'Groups')
    check([r['surface']for r in read(HERE/'next-100.csv')]==[r['surface']for r in queue[:100]],'Next 100')
    check(187222-len(keys)==s['original_gaps_proposed']==178927 and s['cumulative_selected']==179062,'Totals')
    if rebuilt:
        files={k for k in pins if k.endswith(('.csv','.csv.gz'))and k!='text-packs.csv'}|{'summary.json','reader.json.gz','lookup.json.gz.part01'}
        check({p.name for p in rebuilt.iterdir()if p.is_file()}==files,'Rebuilt files')
        for k in files:
            unpack=lambda d:gzip.decompress((d/k).read_bytes())if '.gz'in k else (d/k).read_bytes()
            check(unpack(HERE)==unpack(rebuilt),k)
    if site:
        check(page()==(site/'lisan-347.html').read_bytes(),'Published HTML')
        check(s['reader_sha256']in (site/'pages-analysis-panel.js').read_text('utf8'),'Reader integration')
        check('lisan-347.html'in (site/'dictionary.html').read_text('utf8'),'Dictionary')
    if offline:
        with offline.open('xb') as f:f.write(page(True))
    print('Verified 227 entries, 140 analyses, 87 holds, 58 line images, one missing leaf and 8,295 remaining gaps.')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    for flag in ('rebuilt','offline','site'):args.add_argument('--'+flag,type=Path)
    verify(**vars(args.parse_args()))

