"""무리를 공동주택과 그 밖의 화재 둘로 두고 승수 넷(20분·30분 x 공동·그 밖)을 정한다. 불확실성은 본부 재표집과 주(週) 재표집 두 가지로 구한다."""
def agg(T): return np.array([T[7],T[10]+T[13],T[8],T[11]+T[14]])
def ex4(k): return np.array([k[0],k[1],k[1],k[2],k[3],k[3]],float)
def train4(rows,ref,kind='ai',ys=None,PKx=None,n=40,k0=(110.,75.,220.,40.),tol=.995,log=False,**c):
    """도달 수가 고정 범위의 99.5% 이상이면서 활동시간이 가장 긴 승수. 도달 수가 많으면 승수를 줄이고 적으면 늘린다"""
    RH=rowsH(rows); FT={h:sum21(h,RH[h],PKx,ys,**ref) for h in HQ}; F_=sum(FT.values()); TV={h:v[6] for h,v in FT.items()}; k=np.array(k0,float); best=None
    for q in range(n):
        o,T=fit21(rows,ex4(k),ref,kind,ys,PKx,TV=TV,it=13,**c); r=agg(T)/agg(F_); z=(bool(np.all(r>=tol)),T[4] if np.all(r>=tol) else r.min())
        if best is None or z>best[0]: best=(z,k.copy(),r,T[4]/F_[4])
        if log: print(q,k.round(1),r.round(4),round(T[4]/F_[4],4),flush=True)
        g=300./(1+q/8); k=np.clip(k+np.clip((tol+.0015-r)*g*np.array([4,2,4,1.]),-30,40),0,400)
    k=best[1].round(0); o,T=fit21(rows,ex4(k),ref,kind,ys,PKx,TV=TV,it=17,**c); return k,o,T,F_,agg(T)/agg(F_)
WK=(pd.to_datetime(L['t'] if 't' in L else L['접수일시']).values[i5].astype('datetime64[D]')-np.datetime64('2025-01-01')).astype(int)//7; NWK=WK.max()+1
rng_=np.random.default_rng(7); BW=rng_.integers(0,NWK,(4000,NWK)); hq5=np.array(hqL)[i5]; HX=np.array([HB_.tolist().index(h) if hasattr(HB_,'tolist') else list(HB_).index(h) for h in hq5])
def two(v,w,m=None,ratio=True):
    """v 대 w: [차이(%), 본부 재표집 구간, 주 재표집 구간]. ratio=False이면 화재 비율의 차이(%p)"""
    m=np.ones(len(v),bool) if m is None else m; out=[]
    for ix,n_,B in ((HX,len(HB_),BI),(WK,NWK,BW)):
        a,b,c=(np.bincount(ix[m],x[m].astype(float),n_) for x in (v,w,np.ones(len(v)))); s=lambda x:x[B].sum(1)
        q=100*(s(a)/s(b)-1) if ratio else 100*(s(a)-s(b))/s(c); p=100*(a.sum()/b.sum()-1) if ratio else 100*(a.sum()-b.sum())/c.sum(); out.append([round(float(x),2) for x in np.percentile(q,[2.5,97.5])])
    return [round(float(p),2),*out]
GRK=[(a,a,b,c) for a in(100,150,200,250) for b in(250,350) for c in(40,45,50,55,60,65,70,80)]
def grid4(rows,ref,kind='ai',ys=None,log=False,gr=None,**c):
    """승수를 표에서 고른다: 2021~2024년에 전체 20분·30분 안 도달 건수가 모두 고정 범위 이상이고 공동주택은 99.5% 이상인 것 가운데 활동시간이 가장 긴 것"""
    RH=rowsH(rows); FT={h:sum21(h,RH[h],None,ys,**ref) for h in HQ}; F_=sum(FT.values()); TV={h:v[6] for h,v in FT.items()}; best=None; f=agg(F_); tr=[]
    for k in (gr or GRK):
        o,T=fit21(rows,ex4(k),ref,kind,ys,None,TV=TV,it=13,**c); a=agg(T); al2=((a[0]+a[1])/(f[0]+f[1]),(a[2]+a[3])/(f[2]+f[3])); ap=(a[0]/f[0],a[2]/f[2]); d=min(al2[0]-1,al2[1]-1,ap[0]-.995,ap[1]-.995); z=(d>=0,T[4] if d>=0 else d*1e9); tr.append((k,*np.round(al2+ap,4),round(T[4]/F_[4],4)))
        if best is None or z>best[0]: best=(z,k)
    if log: [print(*t) for t in tr]
    k=best[1]; o,T=fit21(rows,ex4(k),ref,kind,ys,None,TV=TV,it=17,**c); a=agg(T); return k,o,T,F_,dict(만족=bool(best[0][0]),전체=[float((a[0]+a[1])/(f[0]+f[1])),float((a[2]+a[3])/(f[2]+f[3]))],공동=[float(a[0]/f[0]),float(a[2]/f[2])],활동=float(T[4]/F_[4]))
