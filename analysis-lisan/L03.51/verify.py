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
    check(len(table)==len(by)==s['positions']==200 and list(by)==sorted(by),'Positions')
    check(s['methods']==Counter(r['tier']for r in table),'Breakdown')
    check(s['methods']==dict(priority=200),'Categories')
    groups={item[0]:item for item in panel['summary']}
    check(len(groups)==s['forms']==200,'Ranks')
    check(len(panel['notes'])==len(panel['ids'])==len(data['rows'])==200,'Counts')
    for row,item,fields in zip(table,panel['ids'],data['rows'],strict=True):
        n,rank,v,rule=item
        check(row is by[n] and int(row['rank'])==rank and row['variant']==v and rule==row['rule'],n)
        check(all(str(t)==row[k]for k,t in zip(data['fields'],fields,strict=True)),n)
        check(groups[rank][1:3]==[row['surface'],row['prior_status']] and row['note']==panel['notes'][rule],n)
        check(row['excerpt'].count('‹'+row['surface']+'›')==1 and row['previous_note'],n)
        check(row['reader']==path_to(panel['work'],int(row['passage']),n),n)
        check(row['audit']==URL+'lisan-351.html?token='+str(n) and row['earlier_audit']==URL+'lisan-344'+'.html?token='+str(n),n)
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
    for n,pos in {1965340:'ismmas1',1966848:'WAW@ismtak',1966853:'ismtak',2309337:'WAW@f3lirr',
                  2518885:'WAW@hrfgrr@noun@DMT',2612909:'WAW@f3l11',2796137:'hrfgrr@f3l04@DMT',
                  156409:'hrfgrr@ART@noun',385180:'WAW@adjnis',295211:'f3l06'}.items():
        check(by[n]['pos']==pos,n)
    expected={2671134: ('different', 'وزقيا'), 50986: ('different', 'فالطه'), 186230: ('different', 'طو طو'), 296493: ('different', 'تكلة إذا'), 325102: ('different', 'ضغثان'), 332095: ('different', 'بمعنى'), 337258: ('different', 'اثبتوا'), 353602: ('different', 'أقفزة'), 369002: ('faint', 'هأهاءة؟'), 373224: ('different', 'فصبحت'), 417203: ('different', 'ضخمة')}
    for n,r in by.items():
        check((r['assessment'],r['print_reading'])==expected.get(n,('retained',r['surface'])),n)
        check(n not in expected or not r['variant'],n)
    check(Counter(Counter(r['surface'] for r in table).values())=={1:200},'One position per priority')
    check([int(t['queue_rank'])for t in table]==list(range(116,201))+list(range(1,116)),'Priority sequence')
    check(tsv('review.tsv')==gzrows(HERE/'decisions.csv.gz'),'Decision ledger')
    for r in tsv('review.tsv'):
        y=by[int(r['ordinal'])]
        check(all(r[k]==y[k]for k in ('surface','lemma','root_or_key','pos','note','sources')),r['ordinal'])
    check(data['sources']==json.loads((HERE/'sources.json').read_bytes()),'Sources')
    check(all(k in data['sources'] for t in table if t['sources'] for k in t['sources'].split(',')),'Citations')
    accepted=[t for t in table if t['variant']]
    check(accepted==gzrows(HERE/'recovered.csv.gz') and len(accepted)==len(panel['readings'])==s['provisional']==165,'Selections')
    raw=gzrows(HERE/'source-lines.csv.gz')
    for x,r in zip(raw,table,strict=True):
        i=int(x['offset'])
        check(x['ordinal']==r['ordinal'] and x['source_line']==r['source_line'] and x['raw'][i:i+len(r['surface'])]==r['surface'],r['ordinal'])
    for k,fn in [('comparisons','comparisons.csv.gz'),('evidence','parallels.csv.gz')]:
        values=data[k]
        check(csvbytes(values)==(gzip.decompress((HERE/fn).read_bytes())if fn.endswith('.gz')else (HERE/fn).read_bytes()),fn)
        for t in values:
            check(t['ordinal']in by and '‹'+t['matched']+'›' in t['context'],t)
            check(t['reader']==path_to(panel['work'],t['passage'],t['other_ordinal']),t)
    pairs={(r['ordinal'],r['other_ordinal']) for r in data['comparisons']}
    check(len(pairs)==len(data['comparisons'])==48 and len({a for a,b in pairs})==s['comparison_positions']==13,'Matches')
    check(all(r['other_ordinal'] not in by and r['matched']==by[r['ordinal']]['surface']==r['surface'] for r in data['comparisons']),'All comparisons')
    check(Counter(t['kind']for t in data['comparisons'])==s['comparisons']=={'same_spelling':48},'Comparison types')
    refs={(r['ordinal'],r['other_ordinal']) for r in data['evidence']}
    check(len(refs)==len(data['evidence'])==s['context_witnesses']==225 and not pairs&refs,'References')
    check({(1966848,1966853),(2336352,2336841),(2336841,2336352),(2671134,2671133),(385180,385151),(373224,373225),(369002,60512),(373224,353346),(373224,1337367),(353602,1062404)}<=refs,'Linked readings')
    for r in data['evidence']:
        check(r['ordinal'] in by and '‹'+r['matched']+'›' in r['context'] and r['reader']==path_to(panel['work'],r['passage'],r['other_ordinal']),r)
    proposals={int(r['ordinal'])for r in accepted}
    check(sorted(table,key=lambda t:int(t['queue_rank']))==gzrows(HERE/'priority.csv.gz') and {int(r['queue_rank']) for r in table}==set(range(1,201)),'Queue ranks')
    open_rows=gzrows(HERE/'held.csv.gz')
    check(len(open_rows)==s['held']==35 and open_rows==[t for t in table if not t['variant']],'Open items')
    photos=read(HERE/'collation.csv')
    check(photos==[t for t in table if t['scan']] and len(photos)==s['printed']==s['line_images']==200,'Collation')
    check(len({t['scan']for t in photos})==s['printed_pages']==177 and len({t['surface'] for t in photos})==s['scanned_forms']==200,'Pages')
    check(Counter(t['assessment']for t in photos)==s['printing']==dict(retained=189,different=10,faint=1),'Readings')
    for f,group in [('differences',('different','extra')),('uncertain',('faint',)),('retained',('retained',))]:
        check(read(HERE/(f+'.csv'))==[r for r in photos if r['assessment']in group],f)
    check({n for n in pins if n.startswith('lines/')}=={t['crop_file']for t in photos},'Line files')
    check(len({pins[t['crop_file']]for t in photos})==s['unique_crops']==188,'Shared crops')
    scans={r['ordinal']:r for r in tsv('collation.tsv')}
    check(len(scans)==len(photos),'Image ledger')
    page_hashes={}
    for t in photos:
        src=scans[t['ordinal']]
        check(all(t[k]==src[k] for k in ('ordinal','surface','scan','crop_file','print_reading','assessment')),t['ordinal'])
        check(t['line_image']==URL+'analysis-lisan/L03.51/'+t['crop_file'] and pins[t['crop_file']]==src['crop_sha256'],t['ordinal'])
        check(src['page_sha256']==page_hashes.setdefault(t['scan'],src['page_sha256']),t['ordinal'])
        check(src['page_image'].startswith('https://'),t['ordinal'])
        vol=int(t['volume'])
        leaf=int(t['page_end'])-1
        check(int(src['leaf'])==leaf,t['ordinal'])
        check(t['scan']==f"https://archive.org/details/FP10576/{vol:02}_{10575+vol}/page/n{leaf}/mode/1up",t['ordinal'])
    nearby=read(HERE/'context-differences.csv')
    check(len(nearby)==s['neighbour_flags']==5 and csvbytes(data['context_flags'])==(HERE/'context-differences.csv').read_bytes(),'Near targets')
    check([(r['action'],r['ordinal'],r['surface'],r['print_reading']) for r in nearby]==[('Spelling', '2556160', 'يدععوا', 'يدعوا'), ('Overlap start', '2671128', 'وزقي', 'ويزقي'), ('Overlap end', '2671129', 'يزقي', 'ويزقي'), ('Overlap priority', '2671133', 'وزقي', 'وزقيا'), ('Spelling', '373225', 'حابية', 'جابية')],'Context differences')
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
    check(len(keys)==len(active)==s['remaining_blanks']==7551 and not keys&proposals,'Active holds')
    check(set(by)&keys==set(by)-proposals and sum('lisan-351.html?'in r['audit']for r in active)==35,'Active links')
    check(len(queue)==s['next_forms']==6603 and Counter(t['surface'] for t in active)=={t['surface']:int(t['frequency'])for t in queue},'Queue')
    check(sum(int(t['positions'])for t in read(HERE/'hold-groups.csv'))==len(active),'Groups')
    check([r['surface']for r in read(HERE/'next-100.csv')]==[r['surface']for r in queue[:100]],'Next 100')
    check([r['surface']for r in read(HERE/'next-200.csv')]==[r['surface']for r in queue[:200]],'Next 200')
    check(sum(int(t['frequency']) for t in queue[:200])==s['next_200']==200,'Next batch size')
    check([r['surface']for r in queue[-len(open_rows):]]==[r['surface']for r in sorted(open_rows,key=lambda t:int(t['queue_rank']))],'Reviewed holds preserved')
    check(187222-len(keys)==s['original_gaps_proposed']==179671 and s['cumulative_selected']==179806,'Totals')
    check(sum(int(t['frequency']) for t in queue[:100])==s['next_100']==100,'Next size')
    check(len({r['surface'] for r in accepted})==s['proposed_spellings']==165 and len(groups)-len({r['surface'] for r in open_rows})==s['fully_proposed']==165,'Forms')
    check(s['cumulative_selected']==s['original_gaps_proposed']+s['revisions'],'Net total')
    check([r['surface']for r in queue[:3]]==['فيحة','تنفتخ','مزجح'],'Next priorities')
    check(len(data['sources'])==119 and all(v['url'].startswith('https://') for v in data['sources'].values()),'References')
    check(len([t for t in open_rows if t['assessment']=='retained'])==24,'Open analyses matching print')
    footnote=re.search('im.src="data:image/png;base64,([A-Za-z0-9+/=]+)"',(HERE/'template.html').read_text('utf8'))
    check(footnote is not None and digest(base64.b64decode(footnote[1],validate=True))=='8129ee5bd8dab2a7641c5da545cf71fc18bbee65d62912e215ae11905d4f38e9','Footnote on ووذي')
    if rebuilt:
        files={k for k in pins if k.endswith(('.csv','.csv.gz'))and k!='text-packs.csv'}|{'summary.json','reader.json.gz','lookup.json.gz.part01'}
        check({p.name for p in rebuilt.iterdir()if p.is_file()}==files,'Rebuilt files')
        for k in files:
            unpack=lambda d:gzip.decompress((d/k).read_bytes())if '.gz'in k else (d/k).read_bytes()
            check(unpack(HERE)==unpack(rebuilt),k)
    if site:
        check(page()==(site/'lisan-351.html').read_bytes(),'Published HTML')
        check(s['reader_sha256']in (site/'pages-analysis-panel.js').read_text('utf8'),'Reader integration')
        check('pages-analysis-panel.js?v=l03-51' in (site/'index.html').read_text('utf8'),'Cache version')
        check(all(t in (site/'dictionary.html').read_text('utf8')for t in ('lisan-351.html','lisan-350.html','lisan-347-review.html')),'Dictionary')
    if offline:
        with offline.open('xb') as f:f.write(page(True))
    print('Verified 200 priorities, 165 provisional analyses, 35 holds, 200 images on 177 pages and 7,551 remaining gaps.')
if __name__=='__main__':
    args=argparse.ArgumentParser()
    for flag in ('rebuilt','offline','site'):args.add_argument('--'+flag,type=Path)
    verify(**vars(args.parse_args()))

