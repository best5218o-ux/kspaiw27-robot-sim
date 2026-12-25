"""v31: 인명피해 화재·초진 기준의 배치 비교, 충전 가정별 맞바꿈, 기존 방식의 최선, 센터 단위 구간, 소방대와의 차이 → ext12.json"""
s=open('ext9.py').read(); exec(s[:s.index("# 특수대응단과 본부별")]); exec(s[s.index("def busy"):s.index("Dk=D[D.ok]")]); b0=busy
src=open('ext7.py').read(); i=src.index("f=pd.concat([rd("); exec(src[i:src.index("x,_,_=alloc(table(gain(tr[tr.yr<=2023],P)))")]); J4=J[(J.yr==2024)&(J.ctl>=0)]; t3=tr[tr.yr<=2023]; R3=table(gain(t3,P)); spc=np.arange(len(SP))
def cov(G_,c,p=40): return alloc(table(cover(G_,c)),p=p)[0]
P4={'special':(spc,True),'best21':(alloc(R3,p=21)[0],False),'cov30':(cov(t3,30),False),'new':(alloc(R3)[0],False),'all':(np.arange(ns),False)}
h=lambda js,sp_,G_,end='out',q=P:arr(G_,js,sp_)+G_.dep.values+q<G_[end].values
cs=J4[J4.casualty>0]; say('2024 [전체, 초진 전, 인명피해 화재]',{k:[r1(100*h(a,b,J4).mean()),r1(100*h(a,b,J4,'ctl').mean()),r1(100*h(a,b,cs).mean())] for k,(a,b) in P4.items()}); say('2024 수',[len(J4),len(cs)])
say('2024 새 40곳 준비 5분 [전체, 초진 전, 인명피해]',[r1(100*h(P4['new'][0],False,J4,q=5).mean()),r1(100*h(P4['new'][0],False,J4,'ctl',5).mean()),r1(100*h(P4['new'][0],False,cs,q=5).mean())])
say('기존 방식 주행 기준별(2025)',{c:r1(100*h(cov(tr,c),False,te).mean()) for c in (8,10,12,14,16,18,20,25,30)})
# 센터 단위로 다시 뽑은 95% 구간
d_=h(N,False,te).astype(float)-h(spc,True,te); g_=pd.DataFrame({'c':te.c.values,'d':d_}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(5); q_=[]
for _ in range(4000): k=rg.integers(0,len(g_),len(g_)); q_.append(100*g_[k,0].sum()/g_[k,1].sum())
say('차이 95% 구간(센터 단위)',[r1(np.percentile(q_,z)) for z in (2.5,97.5)])
for nm,js,sp_ in (('새',N,False),('특수',spc,True)): say(f'소방대보다 늦는 분 중앙값(준비 10, 5) {nm}',[r1(np.median(arr(te,js,sp_)-te.w.values+q)) for q in (10,5)])
a=arr(te,N)+te.dep.values+10; say('닿은 화재가 그 뒤 더 탄 분 [중앙, 10분 이상 %]',[r1(np.median((te.out.values-a)[a<te.out.values])),r1(100*((te.out.values-a)[a<te.out.values]>=10).mean())])
# 충전 가정별
def busy2(js,q,full,d=D):  # 모두 full분 충전
    d=d.sort_values('t'); t=(d.t-d.t.min()).dt.total_seconds().values/60; free=np.zeros(len(js)); HH=hj[js]; ch=C.hq.values.astype(object); n=go=no=0; idx={x:np.where(HH==x)[0] for x in HQ}
    for i,(c_,w,dp,e,ok) in enumerate(zip(d.c.values,d.w.values,d.dep.values,d.out.values,d.ok.values)):
        k=idx[ch[c_]]; k=k[free[k]<=t[i]+dp]
        if not len(k): no+=1; continue
        a=np.sqrt(TT[js[k],c_]**2+w*w); b=a.argmin(); a=a[b]+dp+q; e=min(max(e,0),2880); go+=1
        if ok and a<e: n+=1; free[k[b]]=t[i]+e+(a-dp-q)+full
        else: m=e-dp-q; free[k[b]]=t[i]+max(e,dp)+max(0,m)+(full if m>0 else 0)
    return 100*n/d.ok.sum(),go,no
def eq2(f):
    g=f(N,5); lo,hi=40,242
    while hi-lo>1: k=(lo+hi)//2; lo,hi=(lo,k) if f(alloc(R,p=k)[0],10)>=g else (k,hi)
    return [r1(f(N,10)),r1(g),hi]
for m in (0,60,120,180): say(f'모두 {m}분 충전',eq2(lambda js,q:busy2(js,q,m)[0]))
x=busy2(N,10,120); say('모두 2시간 출동/못 보냄',[x[1],x[2],r1(x[1]/40),r1(100*x[2]/len(D))])
json.dump(OUT,open('ext12.json','w'),ensure_ascii=False,indent=1)
