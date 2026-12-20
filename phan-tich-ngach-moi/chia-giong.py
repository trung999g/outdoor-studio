import json,re
s=json.load(open('stories/ben-tuong.json',encoding='utf-8'))
# (post index, scene number 1-based) -> speakers of the quotes in order
Q={(0,2):['diu'],(0,3):['diu'],(0,8):['tam'],(0,10):['hanh'],(0,13):['diu'],(0,15):['hanh'],
(1,2):['vy'],(1,8):['hanh'],(1,9):['hanh'],(1,11):['tam'],(1,12):['le','tam'],
(2,2):['le'],(2,4):['diu'],(2,8):['dan'],(2,11):['dan'],(2,10):['hanh','hanh'],(2,12):['le'],(2,15):['diu'],
(3,2):['diu'],(3,3):['le'],(3,7):['hanh'],(3,12):['diu'],(3,15):['hanh']}
out=[]
for pi,p in enumerate(s['posts']):
    segs=[]
    for si,sc in enumerate(p['scenes'],1):
        parts=re.split(r'(“[^”]*”)',sc['voiceover'])
        qs=list(Q.get((pi,si),[]))
        n=sum(1 for x in parts if x.startswith('“'))
        assert n==len(qs),(pi,si,n,qs,sc['voiceover'])
        for x in parts:
            x=x.strip()
            if not x:continue
            who=qs.pop(0) if x.startswith('“') else 'dan'
            if segs and segs[-1][0]==si and segs[-1][1]==who:
                segs[-1][2]+=' '+x
            else:
                segs.append([si,who,x])
    out.append(segs)
json.dump(out,open('stories/ben-tuong/giong.json','w',encoding='utf-8'),ensure_ascii=False,indent=1)
for i,sg in enumerate(out):print(i+1,len(sg),sum(len(x[2]) for x in sg))
