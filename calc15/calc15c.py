"""2021~2024년을 한 해씩 빼고 거점과 기준을 다시 정해 그 해에 시험한다(본부마다 주행시간을 같게 둠)"""
t0=time.time(); YC=pickle.load(open(CK+'YC.pkl','rb'))
def wipe():
    clr()
    for p in [p25,*BY.values(),*PKH.values(),*PK5.values()]:
        for k in [k for k in p if k in('PK4','P04','P14') or (isinstance(k,tuple) and k and k[0]=='Q')]: p.pop(k,None)
P0s,LMs,TGs,ys0,LQTs,PPs=P0,dict(LM),TG,list(ys4),LQT,PP; YR15={}; ACY={}
for y in ys0:
    oth=[k for k in ys0 if k!=y]; Pn=P0s.copy(); ix=np.isin(yrs,oth); Pn[ix]=YC[y][0]; lm=dict(LMs)
    for k in oth: lm[k]=(LMs[k][0],LMs[k][1],YC[y][1][k])
    P0=Pn; setLQ(lm); wipe(); ys4=oth; DD=sum(366 if v==2024 else 365 for v in oth); TG=40*20.*DD; b_=.76/90; xo=None
    for _ in range(4):
        xn,nn,_r=JO(b_,b_*90/2,{}); b_=lam_(xn)
        if xo is not None and set(xo)==set(xn): break
        xo=xn
    kf=fit_rule(xn,'fix',TG); p=BY[y]; PKy={h:PKH[y,h] for h in HQ}; pfx=f'Y{y}|'
    R[pfx+'고정'],HT[pfx+'고정'],AC[pfx+'고정']=met(p,S16(p,xn,full=True,**kf)); runH(pfx+'AI',xn,fitH(xn,'ai',kf,ys=oth),PK=PKy,p=p)
    LQT=np.concatenate([tabQ([q for q in oth if q!=yo],yo) if yo in oth else tabQ(oth,yo) if yo==y else np.ones((len(LM[yo][0]),len(HZ))) for yo in range(2021,2026)]).astype(float); TB2=dict(Pa=PPs,LQm=LQT); runH(pfx+'표초진',xn,fitH(xn,'tab2',kf,ys=oth),PK=PKy,p=p); runH(pfx+'2단계',xn,fitH(xn,'two',kf,ys=oth,grid=GRD),PK=PKy,p=p)
    hy=hqL[p['i']]; sy=lambda v:np.array([v[hy==h].sum() for h in HB_]); ACY[y]={k:sy(AC[pfx+k]) for k in('고정','AI','표초진','2단계')}; ci_=lambda a,b:[round(float(v),1) for v in (100*(ACY[y][a].sum()/ACY[y][b].sum()-1),*np.percentile(100*(ACY[y][a][BI].sum(1)/ACY[y][b][BI].sum(1)-1),[2.5,97.5]))]
    YR15[y]=dict({k:dict(R[pfx+k]) for k in('고정','AI','표초진','2단계')},CI=ci_('AI','고정'),늘어난=int((ACY[y]['AI']>ACY[y]['고정']).sum())); print(y,'겹친 거점',len(set(xn)&set(XJ)),{k:(round(float(R[pfx+k]['주행'])),R[pfx+k]['활동'],float(R[pfx+k]['전체']),float(R[pfx+k]['긴']),float(R[pfx+k]['짧은'])) for k in('고정','AI','표초진','2단계')},'AI-고정',ci_('AI','고정'),'AI-표초진',ci_('AI','표초진'),'AI-2단계',ci_('AI','2단계'),'늘어난 본부',YR15[y]['늘어난'],round(time.time()-t0),flush=True)
P0=P0s; LM=LMs; LQT=LQTs; TB2=dict(Pa=PP,LQm=LQT); setLQ(LM); wipe(); ys4=ys0; TG=TGs; print('복구',met(p25,S16(p25,XJ,full=True,**RL['제안|AI']))[0]['활동'])
ACY[2025]={'고정':sums(AC['제안|고정']),'AI':sums(AC['H|AI']),'표초진':sums(AC['H|표초진']),'2단계':sums(AC['H|2단계'])}
P5={k:sum(ACY[y][k] for y in ACY) for k in('고정','AI','표초진','2단계')}; c5=lambda a,b:[round(float(v),1) for v in (100*(P5[a].sum()/P5[b].sum()-1),*np.percentile(100*(P5[a][BI].sum(1)/P5[b][BI].sum(1)-1),[2.5,97.5]))]
print('다섯 해 합','AI-고정',c5('AI','고정'),'AI-표초진',c5('AI','표초진'),'AI-2단계',c5('AI','2단계'),'늘어난 본부',int((P5['AI']>P5['고정']).sum())); C5={'AI-고정':c5('AI','고정'),'AI-표초진':c5('AI','표초진'),'AI-2단계':c5('AI','2단계')}
