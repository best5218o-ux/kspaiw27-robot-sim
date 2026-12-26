"""2021~2024년을 한 해씩 빼고 거점, kap, 기준을 나머지 해로 다시 정해 그 해에 시험한다."""
t0=time.time(); YC=pickle.load(open(CK+'YC.pkl','rb')); YR16={}; ACY={}
def wipe():
    clr()
    for p in [p25,*BY.values(),*PKH.values(),*PK5.values()]:
        for k in [k for k in p if k in('PK4','P04','P14') or (isinstance(k,tuple) and k and k[0]=='Q')]: p.pop(k,None)
P0s,LMs,TGs,ys0,LQTs,PPs,TB2s=P0,dict(LM),TG,list(ys4),LQT,PP,TB2
for y in ys0:
    oth=[k for k in ys0 if k!=y]; Pn=P0s.copy(); ix=np.isin(yrs,oth); Pn[ix]=YC[y][0]; lm=dict(LMs)
    for k in oth: lm[k]=(LMs[k][0],LMs[k][1],YC[y][1][k])
    P0=Pn; setLQ(lm); wipe(); ys4=oth; DD=sum(366 if v==2024 else 365 for v in oth); TG=40*20.*DD; b_=.76/90; xo=None
    for _ in range(4):
        xn,nn,_r=JO(b_,b_*90/2,{}); b_=lam_(xn)
        if xo is not None and set(xo)==set(xn): break
        xo=xn
    kf=fit_rule(xn,'fix',TG); p=BY[y]; PKy={h:PKH[y,h] for h in HQ}; pfx=f'Y{y}|'; RHn=rowsH(xn)
    LQT=np.concatenate([tabQ([q for q in oth if q!=yo],yo) if yo in oth else tabQ(oth,yo) if yo==y else np.ones((len(LM[yo][0]),len(HZ))) for yo in range(2021,2026)]).astype(float); TB2=dict(Pa=PPs,LQm=LQT)
    fe=sum(S16(PKH[q,h],RHn[h],**kf)[1][2] for q in oth for h in HQ); zz=[]
    for kk in (20.,30.,40.,50.,60.): ko=fitK(xn,'ai',kf,k=kk,ys=oth); zz.append(sum(S16(PKH[q,h],RHn[h],**ko[h])[1][2] for q in oth for h in HQ)/fe)
    ky=float(np.interp(1.,zz,(20.,30.,40.,50.,60.)))
    def yr_(nm,ko=None,k=None):
        if ko is None: r=S16(p,xn,full=True,**k); R[nm],HT[nm],AC[nm]=met(p,r); E_=r[3]
        else: runH(nm,xn,ko,PK=PKy,p=p); E_=ent16(xn,ko,PK=PKy,p=p)
        o_=p['ok'].astype(bool); HT['30'+nm]=HT[nm]&(E_-p['cr']<=30); R[nm]['이른']=round(float(100*HT['30'+nm][o_].mean()),1)
    yr_(pfx+'고정',k=kf); yr_(pfx+'AI',fitK(xn,'ai',kf,k=ky,ys=oth)); yr_(pfx+'표',fitK(xn,'tab2',kf,k=ky,ys=oth)); yr_(pfx+'2단계',fitK(xn,'two3',kf,k=ky,ys=oth)[0])
    hy=hqL[p['i']]; o_=p['ok'].astype(bool); sy=lambda v:np.array([v[hy==h].sum() for h in HB_]); n_=sy(o_); ks=('고정','AI','표','2단계'); ACY[y]={k:sy(AC[pfx+k]) for k in ks}; E3={k:sy(HT['30'+pfx+k]&o_) for k in ks}; ci_=lambda a,b:[round(float(v),1) for v in (100*(ACY[y][a].sum()/ACY[y][b].sum()-1),*np.percentile(100*(ACY[y][a][BI].sum(1)/ACY[y][b][BI].sum(1)-1),[2.5,97.5]))]; ce=lambda a,b:[round(float(v),1) for v in (100*(E3[a].sum()-E3[b].sum())/n_.sum(),*np.percentile(100*(E3[a][BI].sum(1)-E3[b][BI].sum(1))/n_[BI].sum(1),[2.5,97.5]))]
    YR16[y]=dict({k:dict(R[pfx+k]) for k in ks},kap=ky,CI=ci_('AI','고정'),CI2=ci_('AI','2단계'),CI표=ci_('AI','표'),이른=ce('AI','고정'),늘어난=int((ACY[y]['AI']>ACY[y]['고정']).sum())); print(y,'kap',round(ky,1),{k:(round(float(R[pfx+k]['주행'])),float(R[pfx+k]['활동']),R[pfx+k]['이른']) for k in ks},'AI-고정',ci_('AI','고정'),'이른',ce('AI','고정'),'AI-2단계',ci_('AI','2단계'),'AI-표',ci_('AI','표'),'늘어난',YR16[y]['늘어난'],round(time.time()-t0),flush=True)
P0=P0s; LM=LMs; LQT=LQTs; PP=PPs; TB2=dict(Pa=PP,LQm=LQT); setLQ(LM); wipe(); ys4=ys0; TG=TGs
print('복구',runH('검산',XJ,{h:{**K6['AI'][h]} for h in HQ})['활동'])
ACY[2025]={'고정':sums(AC['제안|고정']),'AI':sums(AC['6|AI']),'표':sums(AC['6|표']),'2단계':sums(AC['6|2단계'])}
P5={k:sum(ACY[y][k] for y in ACY) for k in('고정','AI','표','2단계')}; c5=lambda a,b:[round(float(v),1) for v in (100*(P5[a].sum()/P5[b].sum()-1),*np.percentile(100*(P5[a][BI].sum(1)/P5[b][BI].sum(1)-1),[2.5,97.5]))]
C516={'AI-고정':c5('AI','고정'),'AI-표':c5('AI','표'),'AI-2단계':c5('AI','2단계')}; print('다섯 해 합',C516,'늘어난 본부',int((P5['AI']>P5['고정']).sum()))
