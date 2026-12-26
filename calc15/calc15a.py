t0=time.time(); X15={}
def tabQ(yt,yo):
    """용도 x 신고 뒤 경과 x 초진 뒤 경과 표: 5분마다 다시 볼 때 앞으로 h분 뒤에도 탈 비율(yt 해들로 만들어 yo 해의 사건에 붙임)"""
    eb=np.array([0,15,25,40,60,90,1e9]); cb=np.array([-1,0,5,10,20,40,80,1e9]); us=CT['mid']
    def keys(i,t_): un=~((ctl[i]<=t_)&(ctl[i]>0)); return np.digitize(t_,eb)-1,np.where(un,0,np.digitize(np.where(un,0,t_-ctl[i]),cb))
    I_=np.concatenate([LM[y][0] for y in yt]); T_=np.concatenate([LM[y][1] for y in yt]); a,b=keys(I_,T_); wt=1/pd.Series(I_).map(pd.Series(I_).value_counts()).values**.5
    Y=pd.DataFrame(((o_all[I_]-T_)[:,None]>HZ[None])*wt[:,None]); Y['w']=wt; A2=Y.groupby([a,b]).sum(); A3=Y.groupby([us[I_],a,b]).sum(); nh=len(HZ)
    L2={k:r[:nh]/r[nh] for k,r in zip(A2.index,A2.values)}; L3={k:(r[:nh]+30*L2[k[1:]])/(r[nh]+30) for k,r in zip(A3.index,A3.values)}
    i,t_=LM[yo][:2]; a,b=keys(i,t_); return np.minimum.accumulate(np.array([L3.get((u,x,z),L2.get((x,z),np.full(nh,.5))) for u,x,z in zip(us[i],a,b)]),1)
LQT=np.concatenate([tabQ([y for y in ys4 if y!=yo],yo) for yo in ys4]+[tabQ(ys4,2025)]).astype(float); assert LQT.shape==LQ.shape
TB2=dict(Pa=PP,LQm=LQT)
def fit2(rows,tg,**c): b=lam_(rows,tg,**TB2,**c); return {**TB2,'b':b,**c}
run('제안|표초진',XJ,fit2(XJ,TG)); print('표+초진',{a:R['제안|표초진'][a] for a in('주행','활동','전체','긴')},'AI와',ciw('제안|AI','제안|표초진'),'고정과',ciw('제안|표초진','제안|고정'),round(time.time()-t0),flush=True)
for mn in (10,30):
    tg=40.*mn*DAYS4; run(f'_표초진{mn}',XJ,fit2(XJ,tg)); run(f'_AI{mn}',XJ,fit_rule(XJ,'ai',tg)); run(f'_고정{mn}',XJ,fit_rule(XJ,'fix',tg)); print(mn,'분',{k:R[f'_{k}{mn}']['활동'] for k in('고정','표초진','AI')},ciw(f'_AI{mn}',f'_표초진{mn}'),flush=True)
# 본부마다 주행시간을 같게
def hqfit(rows,kind,ref,**c):
    o={}
    for h in HQ:
        r=np.asarray(rows)[np.isin(rows,ST[h])]; f=lambda **k:sum(S16(PKH[y,h],r,**k)[1][6] for y in ys4); tv=f(**ref)
        if kind=='ai': o[h]=solve(lambda z:f(b=z,**c),tv,0.,.6,it=18)
        if kind=='tab2': o[h]=solve(lambda z:f(b=z,**TB2,**c),tv,0.,.6,it=18)
        if kind=='fix': o[h]=solve(lambda z:f(**{**FX,'lim':z},**c),tv,0.,150.,dec=False,it=17)
    return o
oH=hqfit(XJ,'ai',RL['제안|고정']); run('본부맞춤|AI',XJ,{'b':VH(oH,i5)}); a=sums(AC['본부맞춤|AI']); b=sums(AC['제안|고정'])
print('본부 맞춤 AI',{k:R['본부맞춤|AI'][k] for k in('주행','활동','전체','긴','초진전')},ciw('본부맞춤|AI','제안|고정'),cir('본부맞춤|AI','제안|고정',lgm),cir('본부맞춤|AI','제안|고정',okb)); print('본부별 증가율',{h:round(100*(x/y-1),1) for h,x,y in zip(HB_,a,b)},'늘어난 본부',int((a>b).sum()),{h[:4]:round(v*90,2) for h,v in oH.items()},round(time.time()-t0),flush=True)
def drv(nm,k):
    r=S16(p25,XJ,full=True,**k); W=r[4]; g_=W>=0; d=r[2]-r[5]; e_=np.clip(EE[i5],0,2880); hit=okb&(r[3]<e_); rem=np.clip(e_-r[5],0,None); t_=np.where(hit,2*d,2*np.minimum(rem,d)); return sums(np.where(g_,t_,0))/60
print('2025 본부별 주행',{h[:4]:(round(x),round(y),round(z)) for h,x,y,z in zip(HB_,drv('f',RL['제안|고정']),drv('a',RL['제안|AI']),drv('h',RL['본부맞춤|AI']))})
