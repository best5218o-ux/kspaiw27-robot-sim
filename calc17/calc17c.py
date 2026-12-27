"""거점을 새 조건으로 다시 찾는다. 본부마다 (활동시간 + 승수 x 20분·30분 안 도달 수 - lam x 주행시간)이 가장 큰 자리를 하나씩 넣고 바꿔 가며 찾고, 40대는 그 값이 큰 본부부터 나눈다."""
def obj21(h,rows,b,mu,kp):
    a=0.
    for y in ys4: s=S21(PKH[y,h],rows,b=b,kp=kp)[1]; a+=s[4]-mu*s[6]+sum(kp[m*3+z]*s[7+3*z+m] for m in(0,1) for z in range(3))
    return a
def search(arg):
    h,b,mu,nm,k=arg; C=np.asarray(ST[h]); out={}; cur=[]; memo={}; kp=k['kp']
    def F(r):
        z=tuple(sorted(int(v) for v in r))
        if z not in memo: memo[z]=obj21(h,np.array(z),b,mu,kp)
        return memo[z]
    for n in range(1,nm+1):
        best=max(((F(cur+[c]),c) for c in C if c not in cur)); cur=cur+[best[1]]; v=best[0]
        while True:
            cand_=[(F(cur[:i]+cur[i+1:]+[c]),i,c) for i in range(n) for c in C if c not in cur]
            if not cand_: break
            z=max(cand_)
            if z[0]<=v+1e-6: break
            v=z[0]; cur=cur[:z[1]]+cur[z[1]+1:]+[z[2]]
        out[n]=(np.sort(np.array(cur)),v)
    return h,out,len(memo)
def lam21(rows,kp,tg): return solve(lambda z:sum(S21(PKH[y,h],rowsH(rows)[h],b=z,kp=kp)[1][6] for y in ys4 for h in HQ),tg,0.,1.6,it=16)
def bases21(x0,k0=(110.,75.,220.,40.),rounds=3,extra=3,log=True):
    """거점과 승수를 번갈아 맞춘다"""
    x=np.asarray(x0); xo=None; tr=[]
    for q in range(rounds):
        ref=fit_rule(x,'fix',TG); k,o,T,F_,r=train4(x,ref,n=22,k0=k0); b=lam21(x,ex4(k),TG); k0=k
        if log: print(q,'승수',k,'비',r.round(4),'고정 훈련 활동',round(F_[4]/60),'새 기준',round(T[4]/60),'lam',round(b*90,3),round(time.time()-t0),flush=True)
        tr.append((T[4],x.copy(),k,o,ref))
        nm={h:int(np.isin(x,ST[h]).sum()) for h in HQ}; RR,_=joint(b,b*90/90*45 if False else b*45.,k=dict(kp=ex4(k)),extra=extra,nm=nm); xn,nn=alloc10({h:RR[h] for h in HQ})
        if log: print('  바뀐 거점',40-len(set(xn)&set(x)),{sh_(h):v for h,v in nn.items()},round(time.time()-t0),flush=True)
        if set(xn)==set(x): break
        x=xn
    ref=fit_rule(x,'fix',TG); k,o,T,F_,r=train4(x,ref,n=22,k0=k0); tr.append((T[4],x.copy(),k,o,ref)); print('끝',k,r.round(4),round(F_[4]/60),round(T[4]/60),round(time.time()-t0),flush=True)
    return max(tr,key=lambda z:z[0]),tr
def useP(tag=None):
    """새 예측(P17, L17)을 계산에 끼운다. tag=y이면 y년을 뺀 학습(나머지 해끼리도 서로 뺀 모형)"""
    global P0,LM
    P0=P0_old.copy(); LM=dict(LM_old)
    for y in range(2021,2026):
        t='full' if tag is None or y in(tag,2025) else (min(y,tag),max(y,tag)); P0[np.where(yrs==y)[0]]=P17[t,y]; LM[y]=(LM_old[y][0],LM_old[y][1],L17[t,y])
    setLQ(LM); wipe21()
def wipe21():
    clr()
    for p in [p25,*BY.values(),*PKH.values(),*PK5.values()]:
        for k in [k for k in p if k in('PK4','P04','P14') or (isinstance(k,tuple) and k and k[0]=='Q')]: p.pop(k,None)
if 'P0_old' not in globals(): P0_old=P0.copy(); LM_old=dict(LM)
