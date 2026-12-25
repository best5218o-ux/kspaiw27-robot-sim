"""초기 기준(소방대 도착 뒤 10분 안)에서 세팅 2분 단축이 로봇 몇 대와 맞먹는가: 편도 10분, 본부 전체 → out9m.json"""
src=open('run9j.py').read(); exec(src.split("P=lambda h:")[0]); c1_=np.maximum(p25['d'].crew.values,p25['d'].dep.values)
R=search(Gt,14); assert sorted(alloc(R)[0])==sorted(N)
def ten(x,m,q=5):
    globals().__setitem__('TA',np.where((TA0<=m)|own,TA0,9e5)); e=sim(p25,x,q,full=True)[1]; lim(0); return 100*((e<o_)&(e<=c1_+10)&k).sum()/k.sum()
for m in (10,15,9e4):
    t={q:r1(ten(N,m,q)) for q in (0,3,5,7,10)}; cv={n:ten(alloc(R,p=n)[0],m) for n in range(40,91)}; z=ten(N,m,3)
    say(f'편도 {int(m)}',dict(세팅=t,대수=next((n for n,v in cv.items() if v>=z),None),곡선={n:r1(v) for n,v in cv.items() if n%5==0}))
json.dump(OUT,open('out9m.json','w'),ensure_ascii=False,indent=1,default=str)
