"""v33: 거점을 고를 때부터 비는 로봇을 넣는다. 본부마다 대수별로 (정수계획 해에서 출발한) 자리바꿈 탐색 → 본부 사이 동적계획. → out8.json, plans8.npz"""
Z8=open('ext12.py').read(); exec(Z8[:Z8.index("say('2024 [전체")]); OUT.clear()
import ctypes
L=ctypes.CDLL('./sim8.so').sim; dbl=lambda a:np.ascontiguousarray(a,float); pt=lambda a:a.ctypes.data_as(ctypes.c_void_p)
ch=C.hq.values.astype(object); nc=len(C); TA=np.where(np.concatenate([hj,hs])[:,None]==ch[None,:],TT,9e5); same=TA<1.0; same[ns:]=False
print('소방서와 붙어 있는 센터',int(same.any(1)[:ns].sum()))
def pack(d):
    d=d.sort_values('t'); return dict(d=d,n=len(d),t=dbl((d.t-pd.Timestamp('2021-01-01')).dt.total_seconds()/60),c=np.ascontiguousarray(d.c.values,np.int32),w=dbl(d.w),dp=dbl(d.dep),cr=dbl(d.crew),e=dbl(d.out),ok=np.ascontiguousarray(d.ok.values,np.uint8),den=int(d.ok.sum()))
def sim(p,rows,q=10,ride=False,rest=120,req=0,add=0,f=1.,full=False):
    T=dbl(np.where(TA[rows]>=9e5,9e5,TA[rows]*f)); Q=np.full(T.shape,float(q)); rd=np.ascontiguousarray(same[rows] if ride else np.zeros(T.shape),np.uint8); a=np.zeros(p['n']) if full else None; wh=np.zeros(p['n'],np.int32) if full else None; st=np.zeros(3,np.int32)
    h=L(p['n'],pt(p['t']),pt(p['c']),pt(p['w']),pt(p['dp']),pt(p['cr']),pt(p['e']),pt(p['ok']),len(rows),nc,pt(T),pt(Q),pt(rd),ctypes.c_double(rest),req,add,pt(a) if full else None,pt(wh) if full else None,pt(st))
    return (h,a,wh,st) if full else h
def search(G_,nmax,q=10,ride=False,rest=120):
    """본부별 n대의 최선 자리와 닿은 수. 출발점: n-1대 해에 한 곳 더하기, 늘 대기 최적해"""
    st=table(gain(G_[G_.ok],q),nmax=nmax); R_={}; hc=ch[G_.c.values]
    for x in HQ:
        J=np.where(hj==x)[0]; p=pack(G_[hc==x]); R_[x]={}; prev=[]
        for n in range(1,min(nmax,len(J))+1):
            v=lambda s:sim(p,np.array(sorted(s)),q,ride,rest); cand=[max(([*prev,j] for j in J if j not in prev),key=v),list(st[x][n][0])]; bst=None
            for s in cand:
                s=list(s); z=v(s); go=n<len(J)
                while go:
                    go=False; b=max(((v(s[:i]+s[i+1:]+[j]),i,j) for i in range(n) for j in J if j not in s),key=lambda k:k[0])
                    if b[0]>z: z=b[0]; s=s[:b[1]]+s[b[1]+1:]+[b[2]]; go=True
                if bst is None or z>bst[0]: bst=(z,s)
            prev=bst[1]; R_[x][n]=(np.array(sorted(bst[1])),bst[0])
    return R_
def spec(G_,p40=40,q=10):  # 특수대응단에 40대: 본부별 대수를 같은 자료로 가장 유리하게
    hc=ch[G_.c.values]; V={}; lo={x:int((hs==x).sum()) for x in HQ}; fl=lambda x,n:np.resize(ns+np.where(hs==x)[0],n)
    for x in HQ:
        p=pack(G_[hc==x]); V[x]={n:(fl(x,n),sim(p,fl(x,n),q)) for n in range(lo[x],lo[x]+12)}
    st={0:(0,{})}
    for x in HQ:
        ne={}
        for u,(v,pl) in st.items():
            for n in V[x]:
                if u+n<=p40 and v+V[x][n][1]>ne.get(u+n,(-1,))[0]: ne[u+n]=(v+V[x][n][1],{**pl,x:n})
        st=ne
    return np.concatenate([V[x][n][0] for x,n in st[p40][1].items()]),st[p40][1]
Gt=G[G.yr<=2024]; p25=pack(D); P24=pack(G[G.yr==2024]); pc=lambda h,p=p25:r1(100*h/p['den'])
assert [pc(sim(p25,N,q)) for q in (10,5)]==[35.6,43.5]

B8=np.load('plans8.npz')['새']; h,a,wh,st=sim(p25,B8,full=True); d=p25['d']; ok=d.ok.values; l=a-d.dep.values-d.w.values; k=ok&(a<d.out.values)
v=dict(전체=round(float(np.median(l[ok&(wh>=0)])),1),닿은것=round(float(np.median(l[k])),1)); print('늦음',v); json.dump(v,open('ext17.json','w'),ensure_ascii=False)
