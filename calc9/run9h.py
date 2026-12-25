"""2단계 출동과 불이 탄 시간별 결과. 규칙(상한 m, 기다림 L)은 2021~2024년으로 고르고 2025년으로 평가 → out9h.json"""
src=open('run9e.py').read(); exec(src.split("st_of=np.array")[0]); L2=ctypes.CDLL('./sim2.so').sim2; lim(0)
def two(p,x,m,Lw,q=5,rest=120):
    T=dbl(TA[x]); nr=np.ascontiguousarray(own[x]|(TA[x]<=m),np.uint8); n=p['n']; t2=p['t']+p['cr']+Lw; tt=np.concatenate([p['t']+p['dp'],t2]); id_=np.concatenate([np.arange(n)]*2).astype(np.int32); la=np.concatenate([np.zeros(n),np.ones(n)]).astype(np.int32)
    od=np.lexsort((la,np.concatenate([p['t'],t2]))); en=np.full(n,1e9); wh=np.full(n,-1,np.int32); st=np.zeros(2,np.int32); ii,ll,ta=np.ascontiguousarray(id_[od]),np.ascontiguousarray(la[od]),dbl(tt[od])
    h=L2(2*n,pt(ii),pt(ll),pt(ta),pt(p['t']),pt(p['c']),pt(p['w']),pt(p['dp']),pt(p['cr']),pt(p['e']),pt(p['ok']),len(x),nc,pt(T),pt(nr),ctypes.c_double(q),ctypes.c_double(rest),pt(en),pt(wh),pt(st)); return h,en,wh,st
a=two(p25,N,1e5,1e9); assert a[0]==sim(p25,N),(a[0],sim(p25,N))       # 상한이 없으면 원래 모형과 같아야 한다
lim(40); b=sim(p25,N); lim(0); c_=two(p25,N,40,1e9); print('40분만',b,c_[0]); assert b==c_[0]
def py(m,Lw):   # 따로 짠 확인
    T=TA[N]; near=own[N]|(T<=m); fr=np.full(40,-1e18); who={}; h=0; ev=sorted([(t,0,i) for i,t in enumerate(p25['t'])]+[(t+c+Lw,1,i) for i,(t,c) in enumerate(zip(p25['t'],p25['cr']))])
    for tm,l,i in ev:
        E=min(max(p25['e'][i],0),2880); s=p25['dp'][i] if l==0 else p25['cr'][i]+Lw
        if l and (i in who or s>=E): continue
        c=p25['c'][i]; d_=np.where((fr<=p25['t'][i]+s)&(T[:,c]<9e5)&(near[:,c]|(l==1)),np.hypot(T[:,c],p25['w'][i]),np.inf); b=d_.argmin(); v=d_[b]
        if v==np.inf: continue
        who[i]=b
        if p25['ok'][i] and max(s+v+5,p25['cr'][i])<E: h+=1; fr[b]=p25['t'][i]+E+v+120
        else: fr[b]=p25['t'][i]+max(E,s)+max(0,min(E-s,v))
    return h
say('파이썬 대조',[py(40,20),two(p25,N,40,20)[0]]); assert py(40,20)==two(p25,N,40,20)[0]
def res(p,f):
    h,en,wh,st=f; k=p['d'].ok.values; o_=p['d'].out.values; c1_=np.maximum(p['d'].crew.values,p['d'].dep.values); hit=k&(en<o_); B=[(0,15),(15,30),(30,60),(60,9e9)]
    return dict(닿음=r1(100*h/k.sum()),하루=round(int(st[0])/len(N)/365/(p['d'].t.dt.year.nunique()),2),늦은호출=int(st[1]),헛걸음=r1(100*(1-h/st[0])),시간별=[r1(100*hit[k&(o_>=l)&(o_<u)].mean()) for l,u in B],십분안=r1(100*(hit&(en<=c1_+10)).sum()/k.sum()),완진10분전=r1(100*(k&(en+10<o_)).sum()/k.sum()))
ptr=pack(Gt); G1={(m,Lw):res(ptr,two(ptr,N,m,Lw)) for m in (20,30,40) for Lw in (0,10,20,30)}; say('2021~2024 규칙 비교',{f'{m}분·{l}분뒤':[v['닿음'],v['하루'],v['헛걸음'],v['시간별'][3]] for (m,l),v in G1.items()})
say('2025',{f'{m}분·{l}분뒤':res(p25,two(p25,N,m,l)) for m in (30,40) for l in (0,10,20,30)})
def s1(x,on): lim(on); h,en,wh,st,_=sim(p25,x,full=True); lim(0); return res(p25,(h,en,wh,st))
say('한 번에 보내기',{'본부 전체':s1(N,0),'40분':s1(N,40),'30분':s1(N,30),'특수':s1(s40,0),'관할만':s1(O,1),'기존':s1(PZ['기존'],0),'242곳':s1(al_,0)}); say('시간별 화재 수',[int((ok&(o>=l)&(o<u)).sum()) for l,u in ((0,15),(15,30),(30,60),(60,9e9))])
json.dump(OUT,open('out9h.json','w'),ensure_ascii=False,indent=1,default=str)
