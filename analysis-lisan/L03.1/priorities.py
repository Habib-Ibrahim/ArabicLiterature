"""Recalculate the Lisān queue and list new questions about the published L02.24 edition."""
import argparse
from rebuild import read_csv, write_csv, Path, check, sha, ROOT

FULL = '12a13abe322e4b755c056914f9e16183d06c71c6d065235a7c115f1cac5ce7ae'


def queue(folder):
    rows = list(read_csv(folder/'blank-forms.csv'))
    held = list(read_csv(folder/'hadith-review.csv'))
    check(len(held)==351 and sum(r['surface']=='حديث' for r in rows)==1, 'Check the review set')
    r = next(r for r in rows if r['surface']=='حديث')
    h = held[0]
    check(int(r['frequency'])==len(held)+9466 and h['word']==r['surface'], 'Check the counts')
    for k in ('passage','passage_source_line','article','article_line','reader'):
        r[k]=h[k]
    r.update(first_ordinal=h['ordinal'],frequency=str(len(held)),
             example=' '.join((h['left'],'‹حديث›',h['right'])).strip())
    rows.sort(key=lambda x:(-int(x['frequency']),int(x['first_ordinal'])))
    check(sum(int(x['frequency']) for x in rows)==177756, 'Unreconciled remaining positions')
    write_csv(folder/'next-100.csv',list(r),[list(x.values()) for x in rows[:100]])
    print('Remaining top 100',sum(int(x['frequency']) for x in rows[:100]),'positions')


def followup(path,folder):
    check(sha(path.read_bytes())==FULL,'Expected L02.24 full word export')
    columns=['Ordinal','Token ID','QAC','Surface','Context','L02.24 lemma','L02.24 root','L02.24 POS',
             'QAC tags','MASAQ stem tags','MASAQ syntax labels']
    results=[]
    for r in read_csv(path):
        pos=r['L02.24 POS']
        if 'حَدِيث' not in r['L02.24 lemma'] or 'adjkabir' not in pos:
            continue
        check(r['QAC tags'] in ('N','P + N') and r['MASAQ stem tags']=='NOUN_ABSTRACT'
              and r['Surface'] in ('حديث','لحديث') and r['L02.24 root'].endswith('حدث'),r['QAC'])
        results.append([r[k] for k in columns]+[pos.replace('adjkabir','ismtak'),
             'Proposed only','حَدِيث اسم بمعنى خبر أو كلام. انظر مادة حدث، السطر 32716.',
             ROOT.split('?')[0]+'?root=حدث',r['Review'],r['Comparison']])
    check(len(results)==11,'Unexpected number of questions')
    write_csv(folder/'quran-followup-11.csv',columns+['Proposed POS','Status','Note','Lisān','Review','Comparison'],results)
    print(len(results),'noun proposals for review. The published Qurʾān is unchanged.')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('ledger',type=Path)
    parser.add_argument('out',type=Path)
    args=parser.parse_args()
    queue(args.out)
    followup(args.ledger,args.out)
