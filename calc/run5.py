"""20분·30분 두 기준을 함께 본 배치(혼합 목적: 두 기준의 기대 커버리지 합)와 모든 배치의 시간대별 도달률"""
from mex import *
def mex2(d,cuts=((20,.5),(30,.5)),q=.1,p=40,alloc=None,same=False,T=None,xmax=2,K=4,minhq=1,tl=120,single=None):
    T=TP if T is None else T; blocks=[]; nv=ns; rows=[];cols=[];vals=[];lb=[];ub=[];r=0; c=[np.zeros(ns)]; w=(1-q)*q**np.arange(K); mult=np.ones(ns)
    if single: mult=np.array([single[h] for h in hq_of],float)
    for tc,wt in cuts:
        R=T<=tc
        if same: R=R&own
        ii=np.where((d>0)&R.any(0))[0]; m=len(ii); pj,pk=np.where(R[:,ii])
        rows+=[r+np.repeat(np.arange(m),K),r+pk]; cols+=[nv+np.arange(m*K),pj]; vals+=[np.ones(m*K),-mult[pj]]; lb+=[-np.inf]*m; ub+=[0]*m; r+=m
        c.append(-(wt*d[ii][:,None]*w[None,:]).ravel()); nv+=m*K
    if not single: rows.append(np.full(ns,r)); cols.append(np.arange(ns)); vals.append(np.ones(ns)); lb.append(p); ub.append(p); r+=1
    for h in HQ:
        js=np.where(hq_of==h)[0]; rows.append(np.full(len(js),r)); cols.append(js); vals.append(np.ones(len(js))); v=1 if single else (alloc[h] if alloc is not None else None)
        lb.append(minhq if v is None else v); ub.append(np.inf if v is None else v); r+=1
    A_=coo_matrix((np.concatenate(vals),(np.concatenate(rows),np.concatenate(cols))),shape=(r,nv)).tocsr()
    res=milp(np.concatenate(c),constraints=LinearConstraint(A_,lb,ub),integrality=np.concatenate([np.ones(ns),np.zeros(nv-ns)]),bounds=Bounds(0,np.concatenate([np.full(ns,1 if single else xmax),np.ones(nv-ns)])),options={'time_limit':tl,'mip_rel_gap':1e-4})
    x=np.round(res.x[:ns]).astype(int); return (x*mult.astype(int) if single else x),getattr(res,'mip_gap',None)
if __name__=='__main__':
    t0=time.time(); _,al=b1rule(dP); X=dict(zip(('B1','B1C','B1F','B1H','M4','M4H'),np.load('x_v4.npy'))); xs=np.load('xs_v4.npy'); TS=np.nan_to_num(np.load('tt_special_min.npy'),nan=999); hs=np.array(list(pd.read_csv('special_units.csv')['본부']),dtype=object)
    X['H20']=mex(dP,alloc=al,same=True,tcut=20)[0]; X['H20F']=mex(dP,alloc=al,tcut=20)[0]
    for nm,k in {'H2030':dict(alloc=al,same=True),'F2030':dict(alloc=al),'NH2030':dict(same=True),'N2030':dict(),'C2030':dict(single=al)}.items(): X[nm],g=mex2(dP,**k); print(nm,g,round(time.time()-t0))
    cut=(10,15,20,25,30,45); O={}
    f=lambda x,T,h:{'any':[round(static(x,dP,T,False,c),1) for c in cut],'own':[round(static(x,dP,T,True,c,h),1) for c in cut],'r2h':round(replay(x,120,T,h),1),'r2h_own':round(replay(x,120,T,h,True),1)}
    O['B0']=f(xs,TS,hs); print('B0',O['B0'])
    for k,x in X.items(): O[k]=f(x,None,None); print(k,O[k],round(time.time()-t0),flush=True)
    rng=np.random.default_rng(1); 
    json.dump(O,open('result5.json','w'),ensure_ascii=False,indent=1); np.savez('x_v5.npz',**X)
