"""v39: 로봇은 차에 실려 소방대와 함께 떠난다. 닿음 = 로봇 도착 + 세팅 5분(기준). 투입까지 기다리는 시간 dec은 기준 0분. → out9.json, plans9.npz, fig9.npz"""
exec(open('base9.py').read())
Gt=G[G.yr<=2024]; p25=pack(D); P24=pack(G[G.yr==2024]); pc=lambda h,p=p25:r1(100*h/p['den']); d=p25['d']; ok=d.ok.values; o=d.out.values; cr=np.maximum(d.crew.values,d.dep.values); al_=np.arange(ns)
# 따로 짠 파이썬 계산과 대조
def chk(rows,q=5,dec=0,rest=120):
    T=TA[rows]; fr=np.full(len(rows),-1e18); h=0
    for t,c,w,dp,c_,e,k in zip(p25['t'],p25['c'],p25['w'],p25['dp'],p25['cr'],p25['e'],p25['ok']):
        e=min(max(e,0),2880); x=np.where((fr<=t+dp)&(T[:,c]<9e5),np.hypot(T[:,c],w),np.inf); b=x.argmin(); v=x[b]
        if v==np.inf: continue
        inn=max(dp+v+q,c_+dec)
        if k and inn<e: h+=1; fr[b]=t+e+v+rest
        else: fr[b]=t+max(e,dp)+max(0,min(e-dp,v))
    return h
say('파이썬 대조',[chk(N),sim(p25,N)]); assert chk(N)==sim(p25,N)
RB=search(Gt,60); B8,al8,_=alloc(RB); say('새 대수',al8); s40,sal=spec(Gt); say('특수대응단 40대 대수',sal)
mk=lambda G_,c:alloc(table(cover(G_[G_.ok],c)))[0]; mc={c:mk(Gt,c) for c in (8,10,12,14,16,18,20,25,30)}; say('기존 방식 기준별',{c:pc(sim(p25,x)) for c,x in mc.items()}); cb=max(mc,key=lambda c:sim(p25,mc[c]))
PLN={'특수40대':s40,'많은순':busiest(Gt[Gt.ok],al8),f'기존{cb}':mc[cb],'새':B8,'전체242':al_}; Qs=(0,3,5,10,15)
say('2025 세팅 0,3,5,10,15',{k:[pc(sim(p25,x,q)) for q in Qs] for k,x in PLN.items()})
say('2025 투입 결정 0,5,10,15,20 (세팅 5)',{k:[pc(sim(p25,x,dec=v)) for v in (0,5,10,15,20)] for k,x in PLN.items()})
say('세팅 분별',{k:[round(100*sim(p25,x,q)/p25['den'],2) for q in range(21)] for k,x in (('새',B8),('특수40',s40),('전체242',al_))})
say('결정 분별',{k:[round(100*sim(p25,x,dec=q)/p25['den'],2) for q in range(21)] for k,x in (('새',B8),('특수40',s40),('전체242',al_))})
crv={k:round(100*sim(p25,alloc(RB,p=k)[0])/p25['den'],2) for k in [*range(18,41,2),*range(41,131),*range(140,241,10),242]}; say('곡선',crv)
def eqv(p,RR,x,b=3,**k):
    g=sim(p,x,b,**k); return [pc(sim(p,x,5,**k),p),pc(g,p),next((n for n in range(40,243) if sim(p,alloc(RR,p=n)[0],5,**k)>=g),None)]
say('세팅 5→3분=대수',eqv(p25,RB,B8)); say('충전 가정',{m:eqv(p25,RB,B8,rest=m) for m in (0,60,120,180)}); say('투입 안 돼도 충전',eqv(p25,RB,B8,chg=1)+[pc(sim(p25,s40,chg=1))])
pass
def op(x,**k):
    h,en,wh,st,a=sim(p25,x,full=True,**k); u=ok&(wh>=0); hit=ok&(en<o); lag=a-cr; rdy=a+k.get('q',5)<=cr+10; on=same[x][np.maximum(wh,0),d.c.values]&(wh>=0) if k.get('ride') else np.zeros(len(ok),bool)
    return dict(투입=pc(h),도착늦음=r1(np.median(lag[u])),투입된화재도착늦음=r1(np.median(lag[hit])),결정때준비됨=r1(100*(hit&rdy).sum()/ok.sum()),투입된것중결정때준비=r1(100*(hit&rdy).sum()/hit.sum()),투입늦음=r1(np.median((en-cr)[hit])),대원과함께=r1(100*(hit&on).sum()/ok.sum()),하루=round(int(st[0])/len(x)/365,2),출동중투입=r1(100*h/st[0]),못보냄=r1(100*st[1]/p25['n']),완진10분전=r1(100*(ok&(en+10<o)).sum()/ok.sum()),오래탄30=r1(100*(hit&(o>=30)).sum()/(ok&(o>=30)).sum()))
RR=search(Gt,9,ride=True); X8=alloc(RR)[0]
say('운영',{'새':op(B8),'특수40':op(s40),'새 세팅3':op(B8,q=3),'첫 출동차 40':op(X8,ride=True),'첫 출동차 242':op(al_,ride=True),'새 도착 뒤 호출':op(B8,req=1)})
say('도착 뒤 호출',pc(sim(p25,B8,req=1)))
for nm,k in (('T+w',dict(add=1)),('주행 1.5배',dict(f=1.5))): say(nm+' [새, 특수40]',[pc(sim(p25,x,**k)) for x in (B8,s40)])
yr={}
for y in range(2021,2026):
    g_=G[G.yr!=y]; p=pack(G[G.yr==y]); ry=search(g_,60) if y<2025 else RB; yr[y]=[pc(sim(p,spec(g_)[0]),p)]+eqv(p,ry,alloc(ry)[0])
say('해마다 [특수40, 새, 세팅3, 대수]',yr)
g_=G[G.yr<=2023]; r3=search(g_,9); x3,a3,_=alloc(r3); s3=spec(g_)[0]; q4=P24['d'].reset_index(drop=True); q4['i']=q4.index; j=q4.merge(J4[['t','c','out','ctl','casualty']].drop_duplicates(['t','c','out']),on=['t','c','out'],how='left'); j=j[j.ok&(j.ctl>=0)]
def m24(x,**k):
    a=sim(P24,x,full=True,**k)[1][j.i.values]; cs=(j.casualty>0).values; return [r1(100*v.mean()) for v in (a<j.out,a<j.ctl,(a<j.out)[cs],(a<j.ctl)[cs])]
say('2024 [완진, 초진, 인명 완진, 인명 초진]',{'특수40대':m24(s3),'많은순':m24(busiest(g_[g_.ok],a3)),f'기존{cb}':m24(mk(g_,cb)),'새':m24(x3),'전체242':m24(al_)}); say('2024 수',[len(j),int((j.casualty>0).sum())])
A={k:sim(p25,x,full=True)[1]<o for k,x in PLN.items()}; hc=ch[d.c.values]
def ci(a,b,by):
    z=(a.astype(float)-b)[ok]; q=pd.DataFrame({'c':by[ok],'d':z}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); v=[(lambda k:100*q[k,0].sum()/q[k,1].sum())(rg.integers(0,len(q),len(q))) for _ in range(4000)]; return [r1(100*z.mean())]+[r1(np.percentile(v,i)) for i in (2.5,97.5)]
say('차이 구간(본부 단위) 새-특수40',ci(A['새'],A['특수40대'],hc)); say('차이 구간(센터 단위) 새-많은순',ci(A['새'],A['많은순'],d.c.values)); say('본부별 [새, 특수40]',{x:[r1(100*A[k][ok&(hc==x)].mean()) for k in ('새','특수40대')] for x in HQ})
def spread(sites):
    hh=ch[Gt.c.values]; V={x:{n:(np.resize(J,n),sim(pack(Gt[hh==x]),np.resize(J,n))) for n in range(len(J),len(J)+12)} for x,J in sites.items()}; st={0:(0,{})}
    for x in V:
        ne={}
        for u,(v,pl) in st.items():
            for n in V[x]:
                if u+n<=40 and v+V[x][n][1]>ne.get(u+n,(-1,))[0]: ne[u+n]=(v+V[x][n][1],{**pl,x:n})
        st=ne
    return np.concatenate([V[x][n][0] for x,n in st[40][1].items()])
say('소방서 21곳에 40대',pc(sim(p25,spread({x:RB[x][n][0] for x,n in alloc(RB,p=21)[1].items()}))))
top=np.argsort(-np.bincount(Gt.c.values[Gt.ok.values],minlength=nc),kind='stable')[:40]; say('화재 많은 센터 40곳의 몫',r1(100*np.isin(d.c.values[ok],top).mean()))
R=pd.read_csv('../raw_v6/15163122.csv',encoding='cp949',dtype=str,low_memory=False) if open('../raw_v6/15163122.csv','rb').read(3)!=b'\xef\xbb\xbf' else pd.read_csv('../raw_v6/15163122.csv',encoding='utf-8-sig',dtype=str,low_memory=False)
for c in ['접수일시','출동일시','도착일시','완진일시']: R[c]=pd.to_datetime(R[c].str[:16],format='%Y-%m-%d %H:%M',errors='coerce')
R=R[(R['접수일시'].dt.year==2025)&(R['화재유형']!='건축,구조물')]; g=lambda c:(R[c]-R['접수일시']).dt.total_seconds()/60; R['dep'],R['crew'],R['out'],R['t']=g('출동일시'),g('도착일시'),g('완진일시'),R['접수일시']; R['w']=R.crew-R.dep
key={(a,b,c):i for i,(a,b,c) in enumerate(zip(C.hq0,C.st,C.cen))}; R['c']=[key.get(k,-1) for k in zip(R['시도본부'],R['소방서'],R['119안전센터'])]; R=R[(R.c>=0)&R.w.between(0,60)&R.dep.between(0,30)&R.out.between(0,2880)].copy(); R['ok']=False
P_=pack(pd.concat([D,R[['t','c','w','dep','crew','out','ok']]])); say('모든 화재에 출동',{k:(lambda z:[pc(z[0],P_),round(int(z[3][0])/40/365,2),r1(100*z[0]/z[3][0])])(sim(P_,x,full=True)) for k,x in (('새',B8),('특수40',s40))})
say('소방대 도착·완진 중앙값',[float(np.median(d.crew.values[ok])),float(np.median(o[ok])),r1(100*(o[ok]-cr[ok]>10).mean())]); say('fleet',{n:alloc(RB,p=n)[0].tolist() for n in (20,30,40,50,60,70,80,100,120)})
F_={k:np.bincount(d.c.values[ok],weights=A[k][ok],minlength=nc) for k in ('새','특수40대')}; np.savez('fig9.npz',n=np.bincount(d.c.values[ok],minlength=nc),**F_); np.savez('plans9.npz',새=B8,특수40=s40,싣기=X8,많은순=PLN['많은순'],기존=mc[cb]); json.dump(OUT,open('out9.json','w'),ensure_ascii=False,indent=1,default=str)
