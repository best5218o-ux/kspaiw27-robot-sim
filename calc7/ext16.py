"""v34 보완: 10분 넘게 남기고 닿음, 건축물 밖 화재까지 출동, 대수를 빌리지 않은 단순 배치, 닿지 못하면 충전 안 함, 함께 닿기 최대, 본부 단위 구간 → ext16.json"""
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

PL=np.load('plans8.npz'); B8,s40,X8=PL['새'],PL['특수40'],PL['싣기']; d=p25['d']; ok=d.ok.values; o=d.out.values; A={k:sim(p25,x,full=True) for k,x in (('새',B8),('특수40',s40))}
say('닿은 뒤 10분 넘게 더 탄 화재 [새, 특수40]',[r1(100*(ok&(A[k][1]+10<o)).sum()/ok.sum()) for k in ('새','특수40')])
nb=np.bincount(Gt.c.values[Gt.ok.values],minlength=nc); near=np.where(hj[:,None]==ch[None,:],TT[:ns],9e5).argmin(0); w_=np.bincount(near,weights=nb,minlength=ns)
pk=[J[w_[J].argmax()] for x in HQ for J in [np.where(hj==x)[0]]]; r_=[j for j in np.argsort(-w_,kind='stable') if j not in pk]; b2=np.array(pk+r_[:40-len(pk)]); say('화재 많은 순(본부마다 1대 이상, 대수 안 빌림)',pc(sim(p25,b2)))
own=np.array([nb[same[j]].sum() for j in range(ns)]); pk=[J[own[J].argmax()] for x in HQ for J in [np.where(hj==x)[0]]]; r_=[j for j in np.argsort(-own,kind='stable') if j not in pk]; co=np.array(pk+r_[:40-len(pk)]); h,a,wh,st=sim(p25,co,10,True,full=True)
say('함께 닿기를 목표로 고른 소방서 40곳 [함께, 완진 전]',[r1(100*(ok&(wh>=0)&same[co][np.maximum(wh,0),d.c.values]&(a<o)).sum()/ok.sum()),pc(h)])
def rd(p):
    for e in ('utf-8-sig','cp949'):
        try: return pd.read_csv(p,encoding=e,dtype=str,low_memory=False)
        except UnicodeDecodeError: pass
f=rd('../raw_v6/15163122.csv'); 
for c in ['접수일시','출동일시','도착일시','완진일시']: f[c]=pd.to_datetime(f[c].str[:16],format='%Y-%m-%d %H:%M',errors='coerce')
f=f[f['접수일시'].dt.year==2025]; say('2025 전체 화재',[len(f),int((f['화재유형']!='건축,구조물').sum())]); g=lambda c:(f[c]-f['접수일시']).dt.total_seconds()/60
f['dep'],f['crew'],f['out'],f['t']=g('출동일시'),g('도착일시'),g('완진일시'),f['접수일시']; f['w']=f.crew-f.dep; key={(a,b,c):i for i,(a,b,c) in enumerate(zip(C.hq0,C.st,C.cen))}; f['c']=[key.get(k,-1) for k in zip(f['시도본부'],f['소방서'],f['119안전센터'])]
x=f[(f['화재유형']!='건축,구조물')&(f.c>=0)&f.w.between(0,60)&f.dep.between(0,30)&f.out.between(0,2880)].copy(); x['ok']=False; al=pack(pd.concat([D,x[['t','c','w','dep','crew','out','ok']]])); say('건축물 밖 화재 더한 수',len(x))
for k,v in (('새',B8),('특수40',s40)): h,_,_,st=sim(al,v,full=True); say('모든 화재에 출동 '+k,dict(닿음=pc(h,al),하루=round(int(st[0])/40/365,2),닿은비율=r1(100*h/st[0])))
z=(ok*((A['새'][1]<o).astype(float)-(A['특수40'][1]<o)))[ok]; q=pd.DataFrame({'c':ch[d.c.values[ok]],'d':z}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(9); v=[(lambda k:100*q[k,0].sum()/q[k,1].sum())(rg.integers(0,len(q),len(q))) for _ in range(4000)]; say('차이 95% 구간(본부 단위)',[r1(np.percentile(v,i)) for i in (2.5,97.5)])
json.dump(OUT,open('ext16.json','w'),ensure_ascii=False,indent=1,default=str)
