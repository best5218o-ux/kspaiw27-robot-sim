"""v33: 거점을 고를 때부터 비는 로봇을 넣는다. 본부마다 대수별로 (정수계획 해에서 출발한) 자리바꿈 탐색 → 본부 사이 동적계획. → out8.json, plans8.npz"""
Z8=open('ext12.py').read(); exec(Z8[:Z8.index("say('2024 [전체")]); OUT.clear()
import ctypes
L=ctypes.CDLL('./sim8.so').sim; dbl=lambda a:np.ascontiguousarray(a,float); pt=lambda a:a.ctypes.data_as(ctypes.c_void_p)
ch=C.hq.values.astype(object); nc=len(C); TA=np.where(np.concatenate([hj,hs])[:,None]==ch[None,:],TT,9e5); same=TA<1.0; same[ns:]=False
print('소방서와 붙어 있는 센터',int(same.any(1)[:ns].sum()))
def pack(d):
    d=d.sort_values('t'); return dict(d=d,n=len(d),t=dbl((d.t-pd.Timestamp('2021-01-01')).dt.total_seconds()/60),c=np.ascontiguousarray(d.c.values,np.int32),w=dbl(d.w),dp=dbl(d.dep),cr=dbl(d.crew),e=dbl(d.out),ok=np.ascontiguousarray(d.ok.values,np.uint8),den=int(d.ok.sum()))
def sim(p,rows,q=10,ride=False,rest=120,req=0,add=0,f=1.,full=False):
    T=dbl(np.where(TA[rows]>=9e5,9e5,TA[rows]*f)); Q=np.full(T.shape,float(q)); rd=np.ascontiguousarray(same[rows] if ride else np.zeros(T.shape),np.uint8); a=np.zeros(p['n']) if full else None; wh=np.zeros(p['n'],np.int32) if full else None; st=np.zeros(3,np.int32)
    h=L(p['n'],pt(p['t']),pt(p['c']),pt(p['w']),pt(p['dp']),pt(p['cr']),pt(p['e']),pt(p['ok']),len(rows),nc,pt(T),pt(Q),pt(rd),ctypes.c_double(rest),req,add,pt(a) if full else None,pt(wh) if full else None,pt(st))
    return (h,a,wh,st) if full else h
def search(G_,nmax,q=10,ride=False,rest=120):
    """본부별 n대의 최선 자리와 닿은 수. 출발점: n-1대 해에 한 곳 더하기, 늘 대기 최적해"""
    st=table(gain(G_[G_.ok],q),nmax=nmax); R_={}; hc=ch[G_.c.values]
    for x in HQ:
        J=np.where(hj==x)[0]; p=pack(G_[hc==x]); R_[x]={}; prev=[]
        for n in range(1,min(nmax,len(J))+1):
            v=lambda s:sim(p,np.array(sorted(s)),q,ride,rest); cand=[max(([*prev,j] for j in J if j not in prev),key=v),list(st[x][n][0])]; bst=None
            for s in cand:
                s=list(s); z=v(s); go=n<len(J)
                while go:
                    go=False; b=max(((v(s[:i]+s[i+1:]+[j]),i,j) for i in range(n) for j in J if j not in s),key=lambda k:k[0])
                    if b[0]>z: z=b[0]; s=s[:b[1]]+s[b[1]+1:]+[b[2]]; go=True
                if bst is None or z>bst[0]: bst=(z,s)
            prev=bst[1]; R_[x][n]=(np.array(sorted(bst[1])),bst[0])
    return R_
def spec(G_,p40=40,q=10):  # 특수대응단에 40대: 본부별 대수를 같은 자료로 가장 유리하게
    hc=ch[G_.c.values]; V={}; lo={x:int((hs==x).sum()) for x in HQ}; fl=lambda x,n:np.resize(ns+np.where(hs==x)[0],n)
    for x in HQ:
        p=pack(G_[hc==x]); V[x]={n:(fl(x,n),sim(p,fl(x,n),q)) for n in range(lo[x],lo[x]+12)}
    st={0:(0,{})}
    for x in HQ:
        ne={}
        for u,(v,pl) in st.items():
            for n in V[x]:
                if u+n<=p40 and v+V[x][n][1]>ne.get(u+n,(-1,))[0]: ne[u+n]=(v+V[x][n][1],{**pl,x:n})
        st=ne
    return np.concatenate([V[x][n][0] for x,n in st[p40][1].items()]),st[p40][1]
Gt=G[G.yr<=2024]; p25=pack(D); P24=pack(G[G.yr==2024]); pc=lambda h,p=p25:r1(100*h/p['den'])
assert [pc(sim(p25,N,q)) for q in (10,5)]==[35.6,43.5]
RB=search(Gt,60); B8,al8,_=alloc(RB); say('새 대수',al8); say('늘 대기로 고른 거점과 겹침',len(set(B8)&set(N))); say('훈련 닿은 수 [비는 로봇 넣고, 늘 대기]',[sim(pack(Gt),B8),sim(pack(Gt),N)])
s40,sal=spec(Gt); say('특수대응단 40대 대수',sal); s21=ns+np.arange(len(SP))
Qs=(0,5,10,15,20); mk=lambda G_,c:alloc(table(cover(G_[G_.ok],c)))[0]
PLN={'특수21대':s21,'특수40대':s40,'많은순':busiest(Gt[Gt.ok],al8),'늘대기최적':N,'새':B8,'전체242':np.arange(ns)}
mc={c:mk(Gt,c) for c in (8,10,12,14,16,18,20,25,30)}; say('기존 방식 기준별',{c:pc(sim(p25,x)) for c,x in mc.items()}); cb=max(mc,key=lambda c:sim(p25,mc[c])); PLN[f'기존{cb}']=mc[cb]
say('2025 준비 0,5,10,15,20',{k:[pc(sim(p25,x,q)) for q in Qs] for k,x in PLN.items()})
crv={k:sim(p25,alloc(RB,p=k)[0]) for k in list(range(18,40,2))+list(range(40,130))+list(range(130,241,10))+[242]}; say('곡선',{k:round(100*v/p25['den'],2) for k,v in crv.items()}); say('준비 분별',{q:round(100*sim(p25,B8,q)/p25['den'],2) for q in range(0,21)})
def eqv(p,RR,x,a=10,b=5,rest=120,ride=False):
    g=sim(p,x,b,ride,rest); return [pc(sim(p,x,a,False,rest),p),pc(g,p),next((k for k in range(40,243) if sim(p,alloc(RR,p=k)[0],a,False,rest)>=g),None)]
say('5분=대수',eqv(p25,RB,B8)); say('충전 가정',{m:eqv(p25,RB,B8,rest=m) for m in (0,60,120,180)}); say('구간별',{f'{a}→{b}':eqv(p25,RB,B8,a,b) for a,b in ((10,8),(15,10),(20,15))})
# 첫 출동차에 싣기: 소방서와 붙은 센터의 화재에는 대원과 함께, 나머지는 준비 P분
RR=search(Gt,9,ride=True); X8,_,_=alloc(RR)
def rideval(x,q,rd,p=p25):
    h,a,wh,st=sim(p,x,q,rd,full=True); d=p['d']; ok=d.ok.values; on=(wh>=0)&(same[x][np.maximum(wh,0),d.c.values] if rd else False); hit=ok&(a<d.out.values); lt=a-np.maximum(d.crew.values,d.dep.values)
    return dict(닿음=pc(h,p),대원과함께=r1(100*(hit&on).sum()/ok.sum()),늦음중앙=r1(np.median((a-d.dep.values-d.w.values)[ok&(wh>=0)])),출동=int(st[0]),떠남=int(st[1]),못보냄=r1(100*st[2]/p['n']),출동중닿음=r1(100*h/st[0]))
say('싣기',{f'{nm} P{q} {"실음" if rd else "안 실음"}':rideval(x,q,rd) for nm,x in (('새',B8),('싣기용',X8)) for q in (10,5) for rd in (False,True)}); say('특수40 운영',rideval(s40,10,False)); say('싣기=대수',eqv(p25,RB,X8,a=10,b=10,ride=True)); 
say('242곳 모두 싣기',rideval(np.arange(ns),10,True))
say('도착 뒤 호출',{q:pc(sim(p25,B8,q,req=1)) for q in (5,10)}); say('새 준비 20분 대 특수40 준비 10분',[pc(sim(p25,B8,20)),pc(sim(p25,s40,10))]); say('특수40 준비 분별',{q:pc(sim(p25,s40,q)) for q in range(0,11)})
for nm,k in (('T+w',dict(add=1)),('주행 1.5배',dict(f=1.5))): say(nm+' [새, 특수40]',[pc(sim(p25,x,**k)) for x in (B8,s40)])
# 해마다
yr={}
for y in range(2021,2026):
    o=G[G.yr!=y]; p=pack(G[G.yr==y]); ry=search(o,60 if y<2025 else 1) if y<2025 else RB; x=alloc(ry)[0]; yr[y]=[pc(sim(p,spec(o)[0]),p)]+eqv(p,ry,x)
say('해마다 [특수40, 새, 준비5, 대수]',yr)
# 2024 인명피해·초진(거점은 2021~2023)
o=G[G.yr<=2023]; r3=search(o,9); x3=alloc(r3)[0]; s3=spec(o)[0]; d=P24['d'].reset_index(drop=True); d['i']=d.index; j=d.merge(J4[['t','c','out','ctl','casualty']].drop_duplicates(['t','c','out']),on=['t','c','out'],how='left'); j=j[j.ok&(j.ctl>=0)]; print('2024 결합',len(j),(j.casualty>0).sum())
def m24(x,q=10,rd=False):
    a=sim(P24,x,q,rd,full=True)[1][j.i.values]; cs=(j.casualty>0).values; return [r1(100*v.mean()) for v in (a<j.out,a<j.ctl,(a<j.out)[cs],(a<j.ctl)[cs])]
X3=alloc(search(o,9,ride=True))[0]
say('2024 [완진, 초진, 인명 완진, 인명 초진]',{'특수21대':m24(s21),'특수40대':m24(s3),'많은순':m24(busiest(o[o.ok],alloc(r3)[1])),f'기존{cb}':m24(mk(o,cb)),'새':m24(x3),'새 준비5':m24(x3,5),'싣기':m24(X3,10,True),'싣기 준비5':m24(X3,5,True),'전체242':m24(np.arange(ns))}); say('2024 수',[len(j),int((j.casualty>0).sum())])
# 95% 구간(센터 단위)
def ci(x,y,kx={},ky={}):
    a=sim(p25,x,full=True,**kx)[1]; b=sim(p25,y,full=True,**ky)[1]; d=p25['d']; ok=d.ok.values; z=((a<d.out.values).astype(float)-(b<d.out.values))[ok]; g=pd.DataFrame({'c':d.c.values[ok],'d':z}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); q_=[(lambda k:100*g[k,0].sum()/g[k,1].sum())(rg.integers(0,len(g),len(g))) for _ in range(4000)]; return [r1(100*z.mean())]+[r1(np.percentile(q_,v)) for v in (2.5,97.5)]
say('새-특수40 차이',ci(B8,s40)); say('새-늘대기최적',ci(B8,N)); say('새-많은순',ci(B8,PLN['많은순'])); say(f'새-기존{cb}',ci(B8,mc[cb])); say('싣기-새',ci(X8,B8,dict(ride=True)))
lg=p25['d'].ok.values&(p25['d'].out.values>=30); say('30분 이상',{k:r1(100*(sim(p25,x,full=True)[1]<p25['d'].out.values)[lg].mean()) for k,x in {**PLN,'기존30':mc[30]}.items()})
hc=ch[p25['d'].c.values]; okk=p25['d'].ok.values; A1,A2=[sim(p25,x,full=True)[1]<p25['d'].out.values for x in (B8,s40)]; say('본부별 [새, 특수40]',{x:[r1(100*A1[okk&(hc==x)].mean()),r1(100*A2[okk&(hc==x)].mean())] for x in HQ})
np.savez('plans8.npz',새=B8,특수40=s40,싣기=X8,많은순=PLN['많은순'],기존=mc[cb]); json.dump(OUT,open('out8.json','w'),ensure_ascii=False,indent=1,default=str)
