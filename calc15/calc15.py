"""본부마다 주행시간을 같게 둔 비교. 기준은 모두 2021~2024년 화재로 맞추고 2025년 화재로 시험한다."""
t0=time.time(); PK5={h:pk((yrs==2025)&(hqL==h)) for h in HQ}; pos25=pd.Series(np.arange(p25['n']),index=p25['i'])
def rowsH(rows): rows=np.asarray(rows); return {h:rows[bh[rows]==z] for z,h in enumerate(HQ)}
def sumH(h,r,j=6,PKx=None,ys=None,**k): return sum(S16((PKx or PKH)[y,h],r,**k)[1][j] for y in (ys or ys4))
def fitH(rows,kind,ref,ys=None,grid=None,PKx=None,**c):
    """본부마다 ref 규칙과 왕복 주행시간이 같아지는 기준"""
    RH=rowsH(rows); o={}
    for h in HQ:
        r=RH[h]; f=lambda **k:sumH(h,r,6,PKx,ys,**k); tv=f(**ref)
        if kind=='ai': o[h]=dict(b=solve(lambda z:f(b=z,**c),tv,0.,.8,it=19),**c)
        elif kind=='tab': o[h]=dict(TB,b=solve(lambda z:f(b=z,**TB,**c),tv,0.,.8,it=19),**c)
        elif kind=='tab2': o[h]=dict(TB2,b=solve(lambda z:f(b=z,**TB2,**c),tv,0.,.8,it=19),**c)
        elif kind=='once': o[h]=dict(once=True,b=solve(lambda z:f(b=z,once=True,**c),tv,0.,.8,it=19),**c)
        elif kind=='oracle': o[h]=dict(Pa=PO2,LQm=LQO,b=solve(lambda z:f(b=z,Pa=PO2,LQm=LQO,**c),tv,0.,.8,it=19),**c)
        elif kind=='two':
            best=None
            for w,L2 in grid:
                k0=dict(mode=3,own0=1,w=w,a1=L2,**c); l=solve(lambda z:f(lim=z,**k0),tv,0.,60.,dec=False,it=11); k0['lim']=l; e=abs(f(**k0)/tv-1); a=sumH(h,r,4,PKx,ys,**k0); z=(e>.02,e if e>.02 else 0,-a)
                if best is None or z<best[0]: best=(z,k0)
            o[h]=best[1]
    return o
def runH(nm,rows,ko,PK=None,p=None):
    """본부마다 다른 기준으로 돌려 한 해 결과로 합친다"""
    RH=rowsH(rows); P=p25 if p is None else p; PK=PK or PK5; ps=pos25 if p is None else pd.Series(np.arange(P['n']),index=P['i']); n=P['n']; h_=0; st=np.zeros(7); A,E_,Wt=np.full(n,1e9),np.full(n,1e9),np.zeros(n); W=np.full(n,-1,np.int32); H_=np.zeros(n,bool); C_=np.zeros(n)
    for h in HQ:
        p_=PK[h]; r=S16(p_,RH[h],full=True,**ko[h]); j=ps.loc[p_['i']].values; h_+=r[0]; st+=r[1]; A[j],E_[j],Wt[j],W[j]=r[2],r[3],r[5],r[4]
    cap=next(iter(ko.values())).get('cap',90.); R[nm],HT[nm],AC[nm]=met(P,(h_,st,A,E_,W,Wt),cap); R[nm]['활동분']=st[4]; return R[nm]
sh=lambda m:{q:float(m[q]) for q in('출동','주행','활동','전체','짧은','긴','초진전')}
kF=RL['제안|고정']; KH={}
for nm,kd in (('표','tab'),('표초진','tab2'),('AI','ai'),('한번','once'),('상한','oracle')): KH[nm]=fitH(XJ,kd,kF); runH('H|'+nm,XJ,KH[nm]); print(nm,sh(R['H|'+nm]),round(time.time()-t0),flush=True)
KH['2단계']=fitH(XJ,'two',kF,grid=GRD); runH('H|2단계',XJ,KH['2단계']); print('2단계',sh(R['H|2단계']),{h[:4]:(round(k['lim'],1),k['w'],k['a1']) for h,k in KH['2단계'].items()},round(time.time()-t0),flush=True)
kC=RL.get('기존|고정') or fit_rule(xm,'fix',TG); run('기존|고정',xm,kC); kS=fit_rule(xs,'fix',TG); run('특수|고정',xs,kS); run('고정거점|고정',XF,fit_rule(XF,'fix',TG)); run('제안|2단계',XJ,fit_rule(XJ,(20.,50.),TG)); run('제안|한번',XJ,fit_rule(XJ,'once',TG)); run('기존|AI',xm,fit_rule(xm,'ai',TG)); run('고정거점|AI',XF,fit_rule(XF,'ai',TG)); run('제안|모두',XJ,{**FX,'lim':1e9})
KM=fitH(xm,'ai',kC); runH('H|기존AI',xm,KM); KFx=fitH(XF,'ai',RL['고정거점|고정']); runH('H|고정거점AI',XF,KFx); print('기존 거점 AI',sh(R['H|기존AI']),'고정 맞춤 거점 AI',sh(R['H|고정거점AI']))
CI15={}
for a,b in (('H|AI','제안|고정'),('H|AI','H|2단계'),('H|AI','H|표'),('H|AI','H|표초진'),('H|AI','H|한번'),('H|표','제안|고정'),('H|표초진','제안|고정'),('H|2단계','제안|고정'),('H|상한','제안|고정'),('제안|AI','제안|고정'),('제안|AI','H|AI'),('제안|AI','제안|표초진'),('제안|고정','기존|고정'),('제안|고정','특수|고정'),('제안|고정','고정거점|고정'),('H|AI','H|기존AI'),('H|AI','H|고정거점AI'),('H|기존AI','기존|고정')): CI15[a+' - '+b]=dict(활동=ciw(a,b),전체=cir(a,b,okb),긴=cir(a,b,lgm),짧은=cir(a,b,shm)); print(a,'-',b,{q:[float(x) for x in v] for q,v in CI15[a+' - '+b].items()})
x,y=sums(AC['H|AI'])/60,sums(AC['제안|고정'])/60; HQ15={h:(round(float(b),1),round(float(a),1),round(float(100*(a/b-1)),1)) for h,a,b in zip(HB_,x,y)}; print('본부별',HQ15,'늘어난 본부',int((x>y).sum()),round(time.time()-t0))
