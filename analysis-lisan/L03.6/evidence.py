"""Internal cross-references in this edition, indexed by zero-based reader passage.
The phrase must be unique within its passage. These are not independent witnesses.
"""
LINKS=[
    ((1271620,),25059,'والسعيد النهر الذي يسقي الأرض بظواهرها إذا كان مفردا لها'),
    ((873728,),111891,'والقرن بالكسر كفؤك في الشجاعة'),
    ((2446571,),111887,'وأنكر علي بن حمزة أن يكون القرن البعير المقرون بآخر وقال إنما القرن الحبل'),
    ((1742536,),40278,'والغرة الغفلة وقد اغتر'),
    ((1021930,),40516,'والغمر بالكسر العطش قال العجاج'),
    ((1021930,),40517,'حتى إذا ما بلت الأغمارا'),
    ((391689,),55894,'وعرضوا المجلس محضا ماهجا'),
    ((391689,1262009),55895,'أي سقوهم لبنا رقيقا'),
    ((1262009,),17215,'وعرضوا المجلس محضا ماهجا'),
    ((115576,),25164,'والسند جيل من الناس تتاخم بلادهم بلاد أهل الهند'),
    ((2254653,),103075,'والقرمة والقرامة الجلدة المقطوعة منه'),
    ((1202986,2417525),110587,'ومثله قول القلاخ لسوار بن حيان المنقري'),
    ((1202986,),110588,'ومثل سوار رددناه إلى إدرونه ولؤم إصه على'),
    ((2417525,),53153,'ومثل سوار رددناه إلى إدرونه ولؤم أصه على'),
    ((2407252,),24880,'غداة الوبل أو سبد غسيل'),
    ((557817,),110078,'خلاف الوبل أو سبد غسيل'),
    ((1865556,),104792,'الثيل والنجمة والعكرش كله شيء واحد'),
    ((2290525,),84337,'الثيل ورقه كورق البر إلا أنه أقصر'),
    ((411998,730813,730829,2125024,2125032,2136403),96736,'واستعار الثيل لها وإنما هو للبعير'),
    ((1052456,1099188),48160,'الخنس جمع خانس أي متأخر'),
    ((794413,),51230,'في وارس من النخيل قد ذفر'),
    ((794413,1161543),51231,'ذفر كثر قال ابن سيده لم أسمعه إلا هاهنا'),
    ((1161543,),34867,'في وارس من النجيل قد ذفر')
]

def extract(parts,dest):
    from compare import ARABIC,write_csv,WORK,READER,check
    starts={}
    targets={p for _,p,_ in LINKS}
    n=1
    for p,(_,_,text) in enumerate(parts):
        if p in targets:
            starts[p]=n
        n+=len(ARABIC.findall(text))
        if len(starts)==len(targets):
            break
    data=[]
    for group,p,phrase in LINKS:
        line,page,body=parts[p]
        words=ARABIC.findall(body)
        q=phrase.split()
        slots=[i for i in range(len(words)) if words[i:i+len(q)]==q]
        check(len(slots)==1,f'Check {p} {phrase} {words[:24]}')
        first=starts[p]+slots[0]
        link=READER+f'?work={WORK}&passage={p}&token={WORK}.w{first:08d}'
        for target in group:
            data.append([target,first,p,line,page,phrase,link])
    write_csv(dest/'support.csv','target first_ordinal passage passage_line page phrase reader'.split(),sorted(data))
