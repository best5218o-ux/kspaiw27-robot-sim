"""심사 보완 2: 거점 수를 맞춘 비교, 겹침을 넣은 맞바꿈, 1분 기준의 「함께」, 진입 시간 → ext9.json"""
src=open('ext8.py').read(); i=src.index("# 2 접수 때"); exec(src[:i]); src2=src[src.index("def replay"):src.index("say('겹침 모두 보냄'")]
R=table(gain(tr,P),nmax=60)
# 특수대응단과 본부별 거점 수를 똑같이
cnt={h:min(int((hs==h).sum()),max(R[h])) for h in HQ}; X21=np.sort(np.concatenate([R[h][n][0] for h,n in cnt.items()])); x21,_,_=alloc(R,p=21); H_=lambda js,q=P,s=False:arr(te,js,s)+te.dep.values+q<te.out.values
say('21곳: 특수대응단 / 본부별 수를 맞춘 소방서 / 자유 배분 소방서 / 40곳',[r1(100*H_(np.arange(len(SP)),s=True).mean()),r1(100*H_(X21).mean()),r1(100*H_(x21).mean()),r1(100*H_(N).mean())])
late=lambda js:arr(te,js)-te.w.values
for nm,js in (('40곳',N),('242곳',np.arange(ns))): say(f'준비 0분, 소방대보다 늦는 시간(분) 이하 % {nm}',{k:r1(100*(late(js)<=k).mean()) for k in (0,1,2,5)}); 
say('중앙 지연 준비 10분',r1(np.median(late(N)+10)))
def busy(js,q,rest=120,d=D,send=None):
    d=d.sort_values('t'); t=(d.t-d.t.min()).dt.total_seconds().values/60; free=np.zeros(len(js)); HH=hj[js]; ch=C.hq.values.astype(object); n=no=0; idx={h:np.where(HH==h)[0] for h in HQ}
    for i,(c_,w,dp,e,ok) in enumerate(zip(d.c.values,d.w.values,d.dep.values,d.out.values,d.ok.values)):
        k=idx[ch[c_]]; k=k[free[k]<=t[i]+dp]
        if not len(k): no+=1; continue
        a=np.sqrt(TT[js[k],c_]**2+w*w); b=a.argmin(); a=a[b]+dp+q; e=min(max(e,0),2880)
        if ok and a<e: n+=1; free[k[b]]=t[i]+e+(a-dp-q)+rest
        else: free[k[b]]=t[i]+max(e,dp)+max(0,e-dp-q)+(30 if e-dp-q>0 else 0)
    return 100*n/d.ok.sum()
Dk=D[D.ok]
for nm,dd in (('논문 화재만 출동',Dk),('모든 건축물 화재에 출동',D)):
    b5,b10=busy(N,5,d=dd),busy(N,10,d=dd); lo,hi=40,242
    while hi-lo>2:
        k=(lo+hi)//2; lo,hi=(lo,k) if busy(alloc(R,p=k)[0],10,d=dd)>=b5 else (k,hi)
    say('겹침 넣은 맞바꿈 '+nm,{'40대 준비10':r1(b10),'40대 준비5':r1(b5),'같아지는 대수':hi})
# 128대의 표본 구간: 화재를 다시 뽑는다
ks=list(range(90,181,5)); Hk=np.array([H_(alloc(R,p=k)[0]) for k in ks],float); h5=H_(N,5).astype(float); rg=np.random.default_rng(3); q=[]
for _ in range(1000): i_=rg.integers(0,len(te),len(te)); v=Hk[:,i_].mean(1); q.append(np.interp(h5[i_].mean(),np.maximum.accumulate(v),ks))
say('맞바꿈 대수 95% 구간',[round(np.percentile(q,z)) for z in (2.5,97.5)])
json.dump(OUT,open('ext9.json','w'),ensure_ascii=False,indent=1)
