"""완전 정보 상한, 늦은 출동의 구성, 조건을 바꾼 비교, 주행시간 예산, 한 해씩 뺀 시험. 결과는 out17.pkl에 모은다."""
t0=time.time(); S17=globals().get('S17',{}); g0,c0=G['Z고정'],G['C고정']
def save17(): pickle.dump(S17,open(CK+'S17.pkl','wb'))
def cmp21(a,b,m=None): m=okb if m is None else m; return dict(활동=two(a['act'],b['act'],m),**{f'd{t}':two(a['lag']<=t,b['lag']<=t,m,False) for t in LMT},완진전=two(a['hit'],b['hit'],m,False))
end_=np.where(okA,o_all,0.); PO2=(np.clip(end_,0,2880)[:,None]>G_[None]).astype(float); LQO=np.concatenate([(o_all[LM[y][0]][:,None]>LM[y][1][:,None]+HZ[None]) for y in range(2021,2026)]).astype(float)
o,_=fit21(XZ,ex4(kZ),rZ,Pa=PO2,LQm=LQO); f=G['Z완전']=full21(XZ,o); S17['완전정보']=dict(rowT(f),대고정=cmp21(f,g0)); print('완전 정보',{q:round(v,1) for q,v in rowT(f).items()},S17['완전정보']['대고정']['활동'],flush=True)
def late(f):
    go,h=f['go'],f['hit']; ok=okb; return dict(출동=int(go.sum()),도달=int(h.sum()),제외화재=int((go&~ok).sum()),늦음=int((go&ok&~h).sum()),늦음비=float(100*(1-h.sum()/go.sum())),대상만=float(100*(go&ok&~h).sum()/(go&ok).sum()))
S17['늦은출동']={n:late(G[n]) for n in('S고정','C고정','Z고정','Z2단계','Z표','Z식','Z완전')}; print(S17['늦은출동'],flush=True)
# 조건: 승수는 그대로 두고 lam과 고정 범위만 그 조건에서 다시 맞춘다
COND={'세팅3':dict(q=3),'세팅10':dict(q=10),'주행1.5':dict(f=1.5),'배터리60':dict(cap=60.),'배터리180':dict(cap=180.),'지연5':dict(lag=5),'계단0.4':dict(v=.4),'악조건':dict(q=10,cap=60.,f=1.5,lag=5)}; S17['조건']={}
for nm,c in COND.items():
    kk=ex4(kZ); fx=lambda x:fit_rule(x,'fix',TG,**c); rf=fx(XZ); a=full21(XZ,{h:dict(rf) for h in HQ}); o,_=fit21(XZ,kk,rf,**c); b=full21(XZ,o); rc=fx(xm); d=full21(xm,{h:dict(rc) for h in HQ}); S17['조건'][nm]=dict(고정=rowT(a),식=rowT(b),기존=rowT(d),대고정=cmp21(b,a),대기존=cmp21(b,d),공동인명=cmp21(b,a,SETS['공동 인명'])); q=S17['조건'][nm]; print(nm,round(q['기존']['활동']),round(q['고정']['활동']),round(q['식']['활동']),'대고정',q['대고정']['활동'],q['대고정']['d20'][:2],q['대고정']['d30'][:2],'대기존',q['대기존']['활동'][:2],q['대기존']['d20'][0],q['대기존']['d30'][0],round(time.time()-t0),flush=True)
S17['예산']={}
for mn in (5,10,15,20,30,40):
    tg=40.*mn*DAYS4; rf=fit_rule(XZ,'fix',tg); a=full21(XZ,{h:dict(rf) for h in HQ}); o,_=fit21(XZ,ex4(kZ),rf); b=full21(XZ,o); rc=fit_rule(xm,'fix',tg); d=full21(xm,{h:dict(rc) for h in HQ}); S17['예산'][mn]=dict(고정=rowT(a),식=rowT(b),기존=rowT(d),대고정=cmp21(b,a),대기존=cmp21(b,d)); q=S17['예산'][mn]; print(mn,round(q['식']['주행']),round(q['기존']['활동']),round(q['고정']['활동']),round(q['식']['활동']),q['대고정']['활동'],q['대고정']['d20'][:2],q['대고정']['d30'][:2],'대기존',q['대기존']['활동'][:2],q['대기존']['d20'][0],round(time.time()-t0),flush=True)
save17()
