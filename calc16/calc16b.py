"""kap=40으로 모든 비교를 다시 계산한다(본부마다 주행시간을 고정 범위와 같게)."""
t0=time.time(); K6={}; CI16={}
def fin(nm,E_=None):
    if E_ is not None: ENT[nm]=E_
    HT['30'+nm]=HT[nm]&(ENT[nm]-p25['cr']<=30); R[nm]['이른']=round(float(100*HT['30'+nm][okb].mean()),1); x=np.where(np.isfinite(ct5)&(ct5>0),ct5,-1.); a=np.where(HT[nm],np.clip(np.minimum(np.minimum(e5c,x),ENT[nm]+90)-ENT[nm],0,None),0); AC['전'+nm]=a; HT['전'+nm]=HT[nm]&(ENT[nm]<x); R[nm]['초진전활동']=round(float(a.sum()/60)); R[nm]['늦음']=round(float(np.median((ENT[nm]-p25['cr'])[HT[nm]])),1); return R[nm]
ct5=ctl[i5]; e5c=np.clip(EE[i5],0,2880)
def rN(nm,rows,k): run(nm,rows,k); return fin(nm,S16(p25,rows,full=True,**k)[3])
def cmp_(a,b): r=dict(활동=ciw(a,b),전체=cir(a,b,okb),긴=cir(a,b,lgm),짧은=cir(a,b,shm),이른=cir('30'+a,'30'+b,okb),초진전활동=ciw('전'+a,'전'+b),초진전도달=cir('전'+a,'전'+b,okb),본부=int((sums(AC[a])>sums(AC[b])).sum())); r={q:([float(x) for x in v] if isinstance(v,(list,tuple)) else v) for q,v in r.items()}; CI16[a+' - '+b]=r; return r
sh6=lambda m:{q:float(m[q]) for q in('출동','주행','활동','이른','전체','짧은','긴','헛','초진전활동','늦음')}
rN('제안|고정',XJ,kF); print('고정',sh6(R['제안|고정']))
for nm,kd in (('AI','ai'),('표','tab2'),('표만','tab'),('한번','once')): K6[nm]=fitK(XJ,kd,kF); rk('6|'+nm,XJ,K6[nm]); fin('6|'+nm); print(nm,sh6(R['6|'+nm]),round(time.time()-t0),flush=True)
K6['2단계'],G2=fitK(XJ,'two3',kF); rk('6|2단계',XJ,K6['2단계']); fin('6|2단계'); print('2단계',sh6(R['6|2단계']),{h[:4]:(g['w'],round(g['L1'],1),round(g['L2'],1)) for h,g in G2.items()},round(time.time()-t0),flush=True)
aN=lam_(XJ,TG,al=ALK()); rN('6|전국',XJ,dict(b=aN,al=ALK())); rN('6|모두',XJ,{**FX,'lim':1e9}); print('전국',sh6(R['6|전국']),LAMK(dict(b=aN,al=ALK())),'모두',sh6(R['6|모두']))
rN('기존|고정',xm,kC); rN('특수|고정',xs,kS); rN('고정거점|고정',XF,RL['고정거점|고정']); KM6=fitK(xm,'ai',kC); rk('6|기존AI',xm,KM6); fin('6|기존AI'); KF6=fitK(XF,'ai',RL['고정거점|고정']); rk('6|고정거점AI',XF,KF6); fin('6|고정거점AI')
for a,b in (('6|AI','제안|고정'),('6|AI','6|2단계'),('6|2단계','제안|고정'),('6|AI','6|표'),('6|표','제안|고정'),('6|AI','6|한번'),('6|한번','제안|고정'),('6|전국','제안|고정'),('6|전국','6|AI'),('제안|고정','기존|고정'),('제안|고정','특수|고정'),('제안|고정','고정거점|고정'),('6|AI','6|기존AI'),('6|기존AI','기존|고정'),('6|AI','6|고정거점AI')):
    print(a,'-',b,cmp_(a,b))
for k in ('기존|고정','특수|고정','6|기존AI','6|고정거점AI'): print(k,sh6(R[k]))
seH6=lambda a,b:{sh_(h):round(float(100*(x/y-1)),1) for h,x,y in zip(HB_,sums(AC[a]),sums(AC[b]))}
print('본부별',seH6('6|AI','제안|고정')); print('전국',seH6('6|전국','제안|고정')); print('lam',{sh_(h):round(LAMK(K6['AI'][h]),2) for h in HQ},round(time.time()-t0))
