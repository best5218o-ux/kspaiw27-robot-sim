
def allnum(B=300):
    o={}; T0=time.time(); q5=L.iloc[p25['i']]; ok=p25['ok'].astype(bool); out=q5.out.values; cr=p25['cr']; ctl=num(q5['ctl']).values; hc=q5.hq.values; hasc=ok&np.isfinite(ctl)&(ctl>=0)&(ctl<=out)
    say=lambda k,v:(o.__setitem__(k,v),print(k,json.dumps(v,ensure_ascii=False,default=lambda x:x.item() if hasattr(x,'item') else str(x))[:900],round(time.time()-T0),flush=True))
    RN=search10(trn,16,seeds=(PL['새'],PL['기존'],B10)); new,al=alloc10(RN); sp_,sal=spec10(trn); say('대수',al); say('특수 대수',sal)
    # 기존 모형: c분 이내 화재 수 최대
    tr=L[trn&L.ok.astype(bool).values]; gt=gg[trn&L.ok.astype(bool).values]; hq_=tr.hq.values; M={}
    for c in (6,8,10,12,14,16,18,20,25):
        R={}
        for h in HQ:
            J=ST[h]; n_=np.bincount(gt[hq_==h],minlength=X_.shape[1]); K=np.where(n_>0)[0]; A=np.where(X_[np.ix_(J,K)]*hf.get(h,1)<=c,n_[K],0).astype(float); R[h]={n:(lambda x,z:(J[x],z))(*NS['pmed'](A,n)) for n in range(1,min(9,len(J))+1)}
        M[c]=alloc10(R)[0]
    mm={c:pc(S10(p25,x)) for c,x in M.items()}; say('기존 기준별',mm); cb=max(mm,key=lambda c:mm[c][0]); mcl=M[cb]; say('기존 기준',cb)
    # 관할만: 소방서마다 따로 센다
    vo={}; 
    for h in HQ:
        pt=pk(trn&(L.hq.values==h)); 
        for j in ST[h]: vo[j]=S10(pt,[j],lim=-1)[0]
    def own_plan(n):
        s=[max(ST[h],key=lambda j:vo[j]) for h in HQ]; r=sorted((j for j in vo if j not in s),key=lambda j:-vo[j]); return np.array(sorted(s+r[:n-len(s)]))
    cmd=own_plan(40); PLN={'특수대응단':(sp_,{}),'기존':(mcl,{}),'관할만':(cmd,{'lim':-1}),'제안≤10':(new,{'lim':10}),'제안≤15':(new,{'lim':15}),'제안≤20':(new,{'lim':20}),'제안≤40':(new,{'lim':40}),'제안':(new,{}),'전체':(np.arange(nS),{})}
    det={}
    def row(r,kw):
        h,st,A,E,W=S10(p25,r,full=True,**kw); hit=ok&(E<out); det_=dict(hit=hit,early=hit&(E<=cr+10),ctl=(E<ctl)&hasc,long=hit&(out>=60),A=A,W=W); l=ok&(out>=60)
        return det_,[round(st[0]/365/len(r),2)]+[round(v,1) for v in (100*(1-h/st[0]),100*det_['early'].sum()/ok.sum(),100*det_['ctl'].sum()/hasc.sum(),100*hit.sum()/ok.sum(),100*det_['long'].sum()/l.sum())]
    tb={}
    for k,(r,kw) in PLN.items(): det[k],tb[k]=row(r,kw)
    say('표[하루,헛걸음,10분내,초진전,완진전,1시간+]',tb); say('n',[int(ok.sum()),int(hasc.sum()),int((ok&(out>=60)).sum()),float(np.median(out[ok]))])
    def ci(a,b,m):
        z=(a.astype(float)-b)[m]; q=pd.DataFrame({'c':hc[m],'d':z}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); k=rg.integers(0,len(q),(6000,len(q))); v=100*q[k,0].sum(1)/q[k,1].sum(1); return [round(100*z.mean(),1),*np.round(np.percentile(v,[2.5,97.5]),1)]
    l=ok&(out>=60); say('제안-특수 [완진전,10분내,1시간+]',[ci(det['제안'][k],det['특수대응단'][k],m) for k,m in (('hit',ok),('early',ok),('long',l))]); say('제안-기존',ci(det['제안']['hit'],det['기존']['hit'],ok))
    v={h:{n:(np.resize(RN[h][m][0],n),S10(pk(trn&(L.hq.values==h)),np.resize(RN[h][m][0],n))[0]) for n in range(m,m+9)} for h,m in alloc10(RN,21)[1].items()}; s21=alloc10(v,40,nmin={h:min(v[h]) for h in HQ})[0]; say('소방서 21곳 40대',pc(S10(p25,s21)))
    g=S10; F=lambda r,**k:(lambda x:[round(100*x[0]/p25['den'],1),round(100*x[1]/p25['den'],1)])(S10(p25,r,**k))
    say('범위별',{l_:F(new,lim=l_) for l_ in (-1,3,5,8,10,12,15,20,25,30,40,60,90,1e9)})
    q_={q:{k:F(PLN[k][0],q=q,**PLN[k][1]) for k in ('제안','제안≤10','제안≤20','특수대응단')} for q in (0,2,3,4,5,7,10,15,20)}; say('세팅별',q_)
    fl={n:alloc10(RN,n)[0] for n in range(20,91)}; cv={n:F(r) for n,r in fl.items()}; say('대수별',{n:cv[n] for n in (20,30,40,50,60,70,80,90)}); cv10={n:F(r,lim=10) for n,r in fl.items()}; cv20={n:F(r,lim=20) for n,r in fl.items()}
    e=lambda C,i,t:next((n for n in range(40,91) if C[n][i]>=t),None); say('세팅 5→3분과 같은 대수 [완진전, 10분내(≤10), 10분내(≤20)]',[e(cv,0,q_[3]['제안'][0]),e(cv10,1,q_[3]['제안≤10'][1]),e(cv20,1,q_[3]['제안≤20'][1])])
    ow={n:F(own_plan(n),lim=-1) for n in range(40,243,1)}; say('관할만으로 같은 대수',next((n for n in ow if ow[n][0]>=tb['제안'][4]),None)); say('관할만 곡선',{n:ow[n][0] for n in (40,60,80,100,120,140,160,200,242)}); 
    say('출발 지연',{d:F(new,lag=d)+F(new,lag=d,lim=10) for d in (0,2,3,4,5,6,8,10,15)}); say('주행 1.5배',[F(new,f=1.5),F(sp_,f=1.5)]); say('주행 1.2배',[F(new,f=1.2),F(sp_,f=1.2)])
    two,_=alloc10(RN,40,nmin={h:2 if h.startswith(('대구','강원','제주')) else 1 for h in HQ}); say('2대씩',F(two)); hb=lambda k:{h:round(100*k[ok&(hc==h)].mean(),1) for h in HQ}; d2=row(two,{})[0]; a_,b2,c_=hb(det['제안']['hit']),hb(det['특수대응단']['hit']),hb(d2['hit']); say('본부별[제안,특수,2대씩]',{h:[a_[h],b2[h],c_[h]] for h in HQ}); say('2대씩에서 특수보다 낮은 본부',[h for h in HQ if c_[h]<b2[h]])
    y=det['제안']['hit']; lagm=(det['제안']['A']-cr); say('소방대보다 늦음 중앙[보낸 평가화재, 도달]',[round(float(np.median(lagm[ok&(det['제안']['W']>0)&(lagm<1e8)])),1),round(float(np.median(lagm[y])),1)])
    yr={}
    for yy in range(2021,2026):
        m=L.yr.values!=yy; r_,_=alloc10(search10(m,9,seeds=(new,))); s_1,_=spec10(m); pp=pk(L.yr.values==yy); yr[yy]=[round(100*S10(pp,x)[0]/pp['den'],1) for x in (r_,s_1)]
    say('해마다 빼고 [제안,특수]',yr)
    PM={'제안':(new,{}),'특수':(sp_,{}),'제안≤10':(new,{'lim':10}),'제안≤20':(new,{'lim':20}),'기존':(mcl,{})}
    for nm,nz_ in (('위치·보정만',False),('주행 흔들림까지',True)):
        D_=mc(PM,B,noise=nz_); say(nm,{k:[np.round(v.mean(0),1).tolist(),np.round(np.percentile(v,[2.5,97.5],0),1).tolist()] for k,v in D_.items()}); d_=D_['제안']-D_['특수']; say(nm+' 차이',[np.round(d_.mean(0),1).tolist(),np.round(np.percentile(d_,[2.5,97.5],0),1).tolist()])
    o['_plans']={'new':new,'special':sp_,'mclp':mcl,'cmd':cmd,'two':two,'all':np.arange(nS)}; o['_curve']={'n':cv,'own':ow}; o['_fl']=fl; o['_det']=det
    return o
