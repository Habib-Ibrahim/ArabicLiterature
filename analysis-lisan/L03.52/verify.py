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
    check(len(table)==len(by)==s['positions']==400 and list(by)==sorted(by),'Positions')
    check(s['methods']==Counter(r['tier']for r in table),'Breakdown')
    check(s['methods']==dict(priority=400),'Categories')
    groups={item[0]:item for item in panel['summary']}
    check(len(groups)==s['forms']==400,'Ranks')
    check(len(panel['notes'])==len(panel['ids'])==len(data['rows'])==400,'Counts')
    for row,item,fields in zip(table,panel['ids'],data['rows'],strict=True):
        n,rank,v,rule=item
        check(row is by[n] and int(row['rank'])==rank and row['variant']==v and rule==row['rule'],n)
        check(all(str(t)==row[k]for k,t in zip(data['fields'],fields,strict=True)),n)
        check(groups[rank][1:3]==[row['surface'],row['prior_status']] and row['note']==panel['notes'][rule],n)
        check(row['excerpt'].count('‹'+row['surface']+'›')==1 and row['previous_note'],n)
        check(row['reader']==path_to(panel['work'],int(row['passage']),n),n)
        check(row['audit']==URL+'lisan-352.html?token='+str(n) and row['earlier_audit']==URL+'lisan-344'+'.html?token='+str(n),n)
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
    for n,pos in {424079:'noun',489435:'WAW@f3l04pas',490820:'hrfstf@WAW@hrfgrr@ART@ismtak',
                  815050:'WAW@f3l01',911314:'hrfgrr@noun',1153623:'WAW@adj4act',1156196:'FA@lamamr@f3l06',
                  1163473:'WAW@f3l08',1238993:'hrfstf@f3l4rad1',1292959:'ism4mas4'}.items():
        check(by[n]['pos']==pos,n)
    expected={443439: ('different', 'تقدم'), 452435: ('different', 'ألفاظ'), 522339: ('different', 'عدواء'), 582102: ('faint', 'يغتاط؟'), 594745: ('different', 'يخرج'), 646587: ('different', 'مهرودتين'), 717725: ('different', 'مأخوذ'), 723477: ('faint', 'دقيلا؟'), 750657: ('different', 'قذذ'), 755859: ('different', 'جذع'), 760985: ('different', 'حويرا'), 801882: ('different', 'بتقديم'), 847073: ('different', 'جذع'), 870489: ('different', 'ذعر'), 876735: ('different', 'ظهرا'), 882785: ('different', 'ذقنه'), 893714: ('different', 'ينتج'), 940690: ('different', 'غدتان'), 973443: ('different', 'زائدتان'), 978141: ('different', 'لتأكلني'), 981955: ('different', 'فتح'), 1026072: ('faint', 'أتيقن؟'), 1030460: ('different', 'ظبيا'), 1089024: ('faint', 'ويجيئون؟'), 1126178: ('different', 'وساسه'), 1126672: ('different', 'فعلى'), 1127481: ('different', 'الأزد'), 1135792: ('different', 'مجته'), 1160472: ('faint', 'هههه؟'), 1163045: ('different', 'فيقمح'), 1179698: ('different', 'رواهش'), 1193585: ('different', 'ركايا'), 1223238: ('different', 'يقطع'), 1232523: ('faint', 'دليزاذ؟')}
    for n,r in by.items():
        check((r['assessment'],r['print_reading'])==expected.get(n,('retained',r['surface'])),n)
        check(n not in expected or not r['variant'],n)
    check(Counter(Counter(r['surface'] for r in table).values())=={1:400},'One position per priority')
    check([int(t['queue_rank'])for t in table]==list(range(1,401)),'Priority sequence')
    check(tsv('review.tsv')==gzrows(HERE/'decisions.csv.gz'),'Decision ledger')
    for r in tsv('review.tsv'):
        y=by[int(r['ordinal'])]
        check(all(r[k]==y[k]for k in ('surface','lemma','root_or_key','pos','note','sources')),r['ordinal'])
    check(data['sources']==json.loads((HERE/'sources.json').read_bytes()),'Sources')
    check(all(k in data['sources'] for t in table if t['sources'] for k in t['sources'].split(',')),'Citations')
    accepted=[t for t in table if t['variant']]
    check(accepted==gzrows(HERE/'recovered.csv.gz') and len(accepted)==len(panel['readings'])==s['provisional']==318,'Selections')
    raw=gzrows(HERE/'source-lines.csv.gz')
    for x,r in zip(raw,table,strict=True):
        i=int(x['offset'])
        check(x['ordinal']==r['ordinal'] and x['source_line']==r['source_line'] and x['raw'][i:i+len(r['surface'])]==r['surface'],r['ordinal'])
    for k,fn in [('comparisons','comparisons.csv.gz'),('evidence','parallels.csv.gz')]:
        values=data[k]
        if k=='comparisons':
            check(not values and not gzrows(HERE/fn),'No repeated spellings')
            continue
        check(csvbytes(values)==(gzip.decompress((HERE/fn).read_bytes())if fn.endswith('.gz')else (HERE/fn).read_bytes()),fn)
        for t in values:
            check(t['ordinal']in by and '‹'+t['matched']+'›' in t['context'],t)
            check(t['reader']==path_to(panel['work'],t['passage'],t['other_ordinal']),t)
    pairs={(r['ordinal'],r['other_ordinal']) for r in data['comparisons']}
    check(len(pairs)==len(data['comparisons'])==0 and len({a for a,b in pairs})==s['comparison_positions']==0,'Matches')
    check(all(r['other_ordinal'] not in by and r['matched']==by[r['ordinal']]['surface']==r['surface'] for r in data['comparisons']),'All comparisons')
    check(Counter(t['kind']for t in data['comparisons'])==s['comparisons']=={},'Comparison types')
    refs={(r['ordinal'],r['other_ordinal']) for r in data['evidence']}
    check(len(refs)==len(data['evidence'])==s['context_witnesses']==198 and not pairs&refs,'References')
    check({(435156,435157),(502318,1232523),(1232523,502318),(876735,876736),(876735,876737),
           (755859,847073),(815050,815053),(1239866,1286708),(456845,1285035),(1257362,1257391)}<=refs,'Linked readings')
    for r in data['evidence']:
        check(r['ordinal'] in by and '‹'+r['matched']+'›' in r['context'] and r['reader']==path_to(panel['work'],r['passage'],r['other_ordinal']),r)
    proposals={int(r['ordinal'])for r in accepted}
    check(sorted(table,key=lambda t:int(t['queue_rank']))==gzrows(HERE/'priority.csv.gz') and {int(r['queue_rank']) for r in table}==set(range(1,401)),'Queue ranks')
    open_rows=gzrows(HERE/'held.csv.gz')
    check(len(open_rows)==s['held']==82 and open_rows==[t for t in table if not t['variant']],'Open items')
    photos=read(HERE/'collation.csv')
    check(photos==[t for t in table if t['scan']] and len(photos)==s['printed']==s['line_images']==400,'Collation')
    check(len({t['scan']for t in photos})==s['printed_pages']==343 and len({t['surface'] for t in photos})==s['scanned_forms']==400,'Pages')
    check(Counter(t['assessment']for t in photos)==s['printing']==dict(retained=366,different=28,faint=6),'Readings')
    for f,group in [('differences',('different','extra')),('uncertain',('faint',)),('retained',('retained',))]:
        check(read(HERE/(f+'.csv'))==[r for r in photos if r['assessment']in group],f)
    check({n for n in pins if n.startswith('lines/')}=={t['crop_file']for t in photos},'Line files')
    check(len({pins[t['crop_file']]for t in photos})==s['unique_crops']==378,'Shared crops')
    scans={r['ordinal']:r for r in tsv('collation.tsv')}
    check(len(scans)==len(photos),'Image ledger')
    page_hashes={}
    for t in photos:
        src=scans[t['ordinal']]
        check(all(t[k]==src[k] for k in ('ordinal','surface','scan','crop_file','print_reading','assessment')),t['ordinal'])
        check(t['line_image']==URL+'analysis-lisan/L03.52/'+t['crop_file'] and pins[t['crop_file']]==src['crop_sha256'],t['ordinal'])
        check(src['page_sha256']==page_hashes.setdefault(t['scan'],src['page_sha256']),t['ordinal'])
        check(src['page_image'].startswith('https://'),t['ordinal'])
        vol=int(t['volume'])
        leaf=int(t['page_end'])-1
        check(int(src['leaf'])==leaf,t['ordinal'])
        check(t['scan']==f"https://archive.org/details/FP10576/{vol:02}_{10575+vol}/page/n{leaf}/mode/1up",t['ordinal'])
    nearby=read(HERE/'context-differences.csv')
    check(len(nearby)==s['neighbour_flags']==2 and csvbytes(data['context_flags'])==(HERE/'context-differences.csv').read_bytes(),'Near targets')
    check([(r['action'],r['ordinal'],r['surface'],r['print_reading']) for r in nearby]==[('Middle fragment','876736','ر','ظهرا'),('Final fragment','876737','ا','ظهرا')],'Context differences')
    check(by[876735]['surface']+''.join(r['surface'] for r in nearby)==by[876735]['print_reading'],'Word division')
    for r in nearby:
        n=int(r['ordinal'])
        owner=by[int(r['owner_ordinal'])]
        i=int(r['offset'])
        check(n not in by and all(r[k]==owner[k] for k in ('scan','audit','line_image','volume')),n)
        check(r['raw'][i:i+len(r['surface'])]==r['surface'] and r['reader']==path_to(panel['work'],r['passage'],n),n)
    check(all(any(r['surface']==k for r in table)for k in data['main']),'Shortcuts')
    active=gzrows(HERE/'active-holds.csv.gz')
    queue=gzrows(HERE/'next-queue.csv.gz')
    keys={int(t['ordinal'])for t in active}
    check(len(keys)==len(active)==s['remaining_blanks']==7233 and not keys&proposals,'Active holds')
    check(set(by)&keys==set(by)-proposals and sum('lisan-352.html?'in r['audit']for r in active)==82,'Active links')
    check(len(queue)==s['next_forms']==6285 and Counter(t['surface'] for t in active)=={t['surface']:int(t['frequency'])for t in queue},'Queue')
    check(sum(int(t['positions'])for t in read(HERE/'hold-groups.csv'))==len(active),'Groups')
    check([r['surface']for r in read(HERE/'next-100.csv')]==[r['surface']for r in queue[:100]],'Next 100')
    check([r['surface']for r in read(HERE/'next-200.csv')]==[r['surface']for r in queue[:200]],'Next 200')
    check(sum(int(t['frequency']) for t in queue[:200])==s['next_200']==200,'Next batch size')
    check([r['surface']for r in queue[-len(open_rows):]]==[r['surface']for r in sorted(open_rows,key=lambda t:int(t['queue_rank']))],'Reviewed holds preserved')
    check(187222-len(keys)==s['original_gaps_proposed']==179989 and s['cumulative_selected']==180124,'Totals')
    check(sum(int(t['frequency']) for t in queue[:100])==s['next_100']==100,'Next size')
    check(len({r['surface'] for r in accepted})==s['proposed_spellings']==318 and len(groups)-len({r['surface'] for r in open_rows})==s['fully_proposed']==318,'Forms')
    check(s['cumulative_selected']==s['original_gaps_proposed']+s['revisions'],'Net total')
    check([r['surface']for r in queue[:3]]==['وثهت','ملتبجا','لصوبج'],'Next priorities')
    check(len(data['sources'])==113 and all(v['url'].startswith('https://') for v in data['sources'].values()),'References')
    check(len([t for t in open_rows if t['assessment']=='retained'])==48,'Open analyses matching print')
    volumes=json.loads((HERE/'volumes.json').read_bytes())
    check(set(volumes)=={f'{v:02}_{10575+v}.pdf' for v in range(2,8)} and all(re.fullmatch('[a-f0-9]{64}',h) for h in volumes.values()),'PDF manifest')
    check(all(t['page_image']==f"https://archive.org/download/FP10576/{int(t['volume']):02}_{10575+int(t['volume'])}.pdf#page={t['print_page']}" for t in scans.values()),'PDF pages')
    check([r['surface']for r in read(HERE/'next-400.csv')]==[r['surface']for r in queue[:400]],'Next 400')
    check(sum(int(t['frequency'])for t in queue[:400])==s['next_400']==400,'Next priorities')
    if rebuilt:
        files={k for k in pins if k.endswith(('.csv','.csv.gz'))and k!='text-packs.csv'}|{'summary.json','reader.json.gz','lookup.json.gz.part01'}
        check({p.name for p in rebuilt.iterdir()if p.is_file()}==files,'Rebuilt files')
        for k in files:
            unpack=lambda d:gzip.decompress((d/k).read_bytes())if '.gz'in k else (d/k).read_bytes()
            check(unpack(HERE)==unpack(rebuilt),k)
    if site:
        check(page()==(site/'lisan-352.html').read_bytes(),'Published HTML')
        check(s['reader_sha256']in (site/'pages-analysis-panel.js').read_text('utf8'),'Reader integration')
        check('pages-analysis-panel.js?v=l03-52' in (site/'index.html').read_text('utf8'),'Cache version')
        check(all(t in (site/'dictionary.html').read_text('utf8')for t in ('lisan-352.html','lisan-351.html','lisan-347-review.html')),'Dictionary')
    if offline:
        with offline.open('xb') as f:f.write(page(True))
    print('Verified 400 priorities, 318 provisional analyses, 82 holds, 400 images on 343 pages and 7,233 remaining gaps.')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    for flag in ('rebuilt','offline','site'):args.add_argument('--'+flag,type=Path)
    verify(**vars(args.parse_args()))

