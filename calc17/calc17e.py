"""최종 거점·승수·비교. 승수는 3개: 20분 안 도달(모든 화재), 30분 안 도달(공동주택), 30분 안 도달(그 밖)."""
GRK=[(a,a,b,c) for a in(100,150) for b in(350,) for c in(40,45,50,55,60,65,70,80)]
def grid4(rows,ref,kind='ai',ys=None,gr=None,log=False,**c):
    """2021~2024년에 전체 20분·30분 안 도달 건수가 고정 범위 이상이고 공동주택은 99% 이상인 승수 가운데 활동시간이 가장 긴 것(없으면 가장 덜 모자란 것)"""
    RH=rowsH(rows); FT={h:sum21(h,RH[h],None,ys,**ref) for h in HQ}; F_=sum(FT.values()); TV={h:v[6] for h,v in FT.items()}; best=None; f=agg(F_)
    for k in (gr or GRK):
        o,T=fit21(rows,ex4(k),ref,kind,ys,None,TV=TV,it=13,**c); a=agg(T); al2=((a[0]+a[1])/(f[0]+f[1]),(a[2]+a[3])/(f[2]+f[3])); ap=(a[0]/f[0],a[2]/f[2]); d=min(al2[0]-1,al2[1]-1,ap[0]-.99,ap[1]-.99); z=(d>=0,T[4] if d>=0 else d*1e9)
        if log: print(k,np.round(al2+ap,4),round(T[4]/F_[4],4))
        if best is None or z>best[0]: best=(z,k)
    k=best[1]; o,T=fit21(rows,ex4(k),ref,kind,ys,None,TV=TV,it=17,**c); a=agg(T); return k,o,T,F_,dict(만족=bool(best[0][0]),전체=[float((a[0]+a[1])/(f[0]+f[1])),float((a[2]+a[3])/(f[2]+f[3]))],공동=[float(a[0]/f[0]),float(a[2]/f[2])],활동=float(T[4]/F_[4]))
def bases17(x0,rounds=6,extra=3,log=True):
    """거점 탐색과 승수 결정을 번갈아 되풀이해 거점이 더 바뀌지 않을 때까지"""
    x=np.sort(np.asarray(x0)); tr=[]
    for q in range(rounds):
        ref=fit_rule(x,'fix',TG); k,o,T,F_,g=grid4(x,ref); b=lam21(x,ex4(k),TG); v=T[4]+sum(ex4(k)[m*3+z]*T[7+3*z+m] for m in(0,1) for z in range(3)); tr.append((x,k,o,ref,g,b*90))
        nm={h:int(np.isin(x,ST[h]).sum()) for h in HQ}; RR,_=joint(b,b*45.,k=dict(kp=ex4(k)),extra=extra,nm=nm); xn,nn=alloc10({h:RR[h] for h in HQ}); xn=np.sort(xn); c=40-len(set(xn)&set(x))
        if log: print(q,'승수',k,{a:np.round(z,4).tolist() if not isinstance(z,bool) else z for a,z in g.items()},'lam',round(b*90,3),'바뀔 거점',c,round(time.time()-t0),flush=True)
        if c==0: break
        x=xn
    return tr[-1]
def fit2K21(rows,ref,k4,ys=None):
    """2단계 규칙: 본부마다 48가지 중 활동시간 + 승수 x 이른 도달 수가 가장 큰 것"""
    kp=ex4(k4); RHx=rowsH(rows); best={h:((False,-1e9),None) for h in HQ}; ys_=ys or ys4; TV={h:sum21(h,RHx[h],None,ys_,**ref)[6] for h in HQ}
    for w in WG:
        base=np.where(un0&(T0_>=w),.9,0.)[:,None]*np.ones((1,LQT.shape[1]))
        for r in RT_:
            K0=dict(own0=1,Pa=np.full_like(P0,.9/r),LQm=base)
            for h in HQ:
                f=lambda z:sum21(h,RHx[h],None,ys_,b=z,**K0)[6]; b=solve(f,TV[h],0.,3.,it=15); s=sum21(h,RHx[h],None,ys_,b=b,**K0); e=abs(s[6]-TV[h])/max(TV[h],1.); a=s[4]+sum(kp[m*3+z]*s[7+3*z+m] for m in(0,1) for z in range(3)); z=(e<=.02,a if e<=.02 else -e)
                if z>best[h][0]: best[h]=(z,dict(w=w,r=r,b=b,L1=.9/r/b if b else 1e9,L2=.9/b if b else 1e9))
        dropQ(base)
    return {h:dict(own0=1,b=g['b'],Pa=np.full_like(P0,.9/g['r']),LQm=np.where(un0&(T0_>=g['w']),.9,0.)[:,None]*np.ones((1,LQT.shape[1]))) for h,(_,g) in best.items()},{h:g for h,(_,g) in best.items()}
def rowT(f,m=None):
    ok=okb if m is None else m; h=f['hit']; return dict(출동=int(f['st'][0]),주행=float(f['st'][6]/60),활동=float(f['act'].sum()/60),d20=float(100*(f['lag'][ok]<=20).mean()),d30=float(100*(f['lag'][ok]<=30).mean()),완진전=float(100*h[ok].mean()),긴=float(100*h[lgm].mean()),짧은=float(100*h[shm].mean()),늦음=float(100*(1-h.sum()/f['go'].sum())),중앙=float(np.median(f['lag'][h])))
