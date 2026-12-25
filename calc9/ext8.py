"""심사 보완: 헛출동과 보낼 화재 고르기, 혼합 배치, 조금 늦게 뒤따르는 화재 → ext8.json"""
import model7 as m
from model7 import *
PL=dict(np.load('plans7.npz')); N=PL['새10']; P=10; tr=F[F.yr<=2024]; te=F[F.yr==2025]
# 1 건축물 화재 전부(자체 진화, 도착 때 꺼진 화재 포함)
def rd(p):
    for e in ('utf-8-sig','cp949'):
        try: return pd.read_csv(p,encoding=e,dtype=str,low_memory=False)
        except UnicodeDecodeError: pass
f=rd('../raw_v6/15163122.csv'); f=f[f['화재유형']=='건축,구조물']; T=lambda c:pd.to_datetime(f[c].str[:16],format='%Y-%m-%d %H:%M',errors='coerce'); t=T('접수일시'); mn=lambda c:(T(c)-t).dt.total_seconds()/60
key={(str(r.hq0),str(r.st),str(r.cen)):i for i,r in C.iterrows()}
G=pd.DataFrame({'t':t,'yr':t.dt.year,'dep':mn('출동일시'),'crew':mn('도착일시'),'out':mn('완진일시'),'fl':pd.to_numeric(f['발화층'],errors='coerce'),'place':f['장소'].fillna('미상'),'self':f['진압결과']=='자체진화','c':[key.get((str(a),str(b),str(c)),-1) for a,b,c in zip(f['시도본부'],f['소방서'],f['119안전센터'])]}); n0=(G.yr==2025).sum()
G['w']=G.crew-G.dep; G=G[(G.c>=0)&(G.dep>=0)&(G.w>=0)&(G.w<=60)&(G.dep<=30)].copy(); G['ok']=(~G.self)&(G.out>G.crew)&(G.out<=2880)
G['a']=arr(G,N)+G.dep.values+P; G['h']=G.ok&(G.a<G.out); D=G[G.yr==2025]; say('2025 전체 건축물 화재',{'원자료':int(n0),'쓴 것':len(D),'닿음 분모(논문)':int(D.ok.sum()),'닿은 화재':int(D.h.sum()),'모두 보낼 때 닿는 %':r1(100*D.h.mean()),'1대 한 해 출동':round(len(D)/40)})
# 2 접수 때 아는 것만으로 닿을 확률을 추정(2021~2024로 학습): 장소, 지하 여부, 시각, 거점→센터 시간, 센터 평소 주행시간
from sklearn.ensemble import HistGradientBoostingClassifier as GB
from sklearn.metrics import roc_auc_score
hN=np.where(hj[N][:,None]==C.hq.values.astype(object)[None,:],TT[N],9e5).min(0); L=G[G.yr<=2024]; mw=L.groupby('c').w.mean(); pl={k:i for i,k in enumerate(L.place.value_counts().index[:40])}
fx=lambda d:np.c_[d.place.map(pl).fillna(40),(d.fl<0).astype(int),d.t.dt.hour,hN[d.c.values],d.c.map(mw).fillna(mw.mean())]
g=GB(max_iter=150,learning_rate=.06,max_leaf_nodes=15,l2_regularization=1,categorical_features=[0],random_state=0).fit(fx(L),L.h); p=g.predict_proba(fx(D))[:,1]; o=np.argsort(-p); H=D.h.values[o]; say('가려 보내기 AUC',round(roc_auc_score(D.h,p),3))
cu=np.cumsum(H); say('확률 높은 순서로 보낼 때 {출동 %: [닿는 %, 지킨 %, 1대 한 해 출동]}',{q:(lambda k:[r1(100*cu[k-1]/k),r1(100*cu[k-1]/H.sum()),round(k/40)])(int(len(D)*q/100)) for q in (20,30,40,50,60,70,80,100)})
big=D.out.values[o]>=30; lh=H&big; say('30분 이상 탄 닿은 화재 가운데 지킨 %',{q:r1(100*lh[:int(len(D)*q/100)].sum()/lh.sum()) for q in (30,40,50,60,70)})
th=np.quantile(g.predict_proba(fx(L))[:,1],.5); say('2021~2024 중앙값을 문턱으로',[r1(100*(p>=th).mean()),r1(100*D.h.values[p>=th].mean()),r1(100*D.h.values[p>=th].sum()/D.h.sum())])
bl=L.groupby('place').h.mean(); q0=D.place.map(bl).fillna(0).values; o2=np.argsort(-q0,kind='stable'); say('장소만 쓸 때 50% 출동',r1(100*D.h.values[o2][:len(D)//2].sum()/D.h.sum()))
# 3 겹침: 모두 보낼 때와 가려 보낼 때(모든 건축물 화재 기준, 충전 2시간)
def replay(d,send):
    d=d.assign(s=send).sort_values('t'); t=(d.t-d.t.min()).dt.total_seconds().values/60; free=np.zeros(40); HH=hj[N]; ch=C.hq.values.astype(object); n=no=0
    for i,(c_,w,dp,e,ok,s) in enumerate(zip(d.c,d.w,d.dep,d.out,d.ok,d.s)):
        if not s: continue
        k=np.where((HH==ch[c_])&(free<=t[i]+dp))[0]
        if not len(k): no+=1; continue
        a=np.sqrt(TT[N[k],c_]**2+w*w); b=a.argmin(); a=a[b]+dp+P; e=min(max(e,0),2880)
        if ok and a<e: n+=1; free[k[b]]=t[i]+e+(a-dp-P)+120
        else: free[k[b]]=t[i]+max(e,dp)+max(0,e-dp-P)+(30 if e-dp-P>0 else 0)
    return {'논문 분모 닿음 %':r1(100*n/d.ok.sum()),'보낼 로봇 없음 %':r1(100*no/d.s.sum())}
say('겹침 모두 보냄',replay(D,np.ones(len(D),bool))); s=np.zeros(len(D),bool); s[o[:len(D)//2]]=True; say('겹침 절반만 보냄',replay(D,s))
# 4 혼합 배치: 특수대응단 21곳에 19대를 더함 / 소방서 242곳과 특수대응단 21곳을 모두 후보로
A=gain(tr,P); lim=(tr.out-tr.dep-P).values; w=tr.w.values; c=tr.c.values; AS=np.zeros((len(SP),len(C)))
for j in range(len(SP)): ok=np.sqrt(TT[ns+j][c]**2+w**2)<lim; AS[j]=np.bincount(c[ok],minlength=len(C))
AS[hs[:,None]!=C.hq.values.astype(object)[None,:]]=0
def solve(fix,total):
    st={0:(0.,[])}
    for h in HQ:
        J=np.where(hj==h)[0]; SJ=np.where(hs==h)[0]; K=np.where(C.hq==h)[0]; B=np.vstack([A[np.ix_(J,K)],AS[np.ix_(SJ,K)]]); ids=list(J)+[ns+s for s in SJ]; opt={}
        for n in range(0,10):
            if fix:
                base=AS[np.ix_(SJ,K)].max(0); Q=np.maximum(A[np.ix_(J,K)]-base,0)
                if n==0: opt[0]=([ns+s for s in SJ],base.sum())
                elif n<len(J): x,z=pmed_inc(A[np.ix_(J,K)],base,n); opt[n]=([ns+s for s in SJ]+[J[i] for i in x],z)
            elif 1<=n<len(ids): x,z=pmed(B,n); opt[n]=([ids[i] for i in x],z)
        ne={}
        for u,(v,q) in st.items():
            for n,(x,z) in opt.items():
                if u+n<=total and v+z>ne.get(u+n,(-1,))[0]+1e-9: ne[u+n]=(v+z,q+x)
        st=ne
    return np.array(sorted(st[total][1]))
def pmed_inc(B,base,n):
    # 이미 있는 특수대응단을 가상의 첫 후보로 두고 반드시 고르게 한다
    b=np.vstack([B,base*1.0]); nj=len(b); pj,pi=np.where(b>0); m_=len(pj); ni=b.shape[1]
    r=[np.arange(m_),np.arange(m_),m_+pi,np.full(nj,m_+ni)]; cc=[nj+np.arange(m_),pj,nj+np.arange(m_),np.arange(nj)]; v=[np.ones(m_),-np.ones(m_),np.ones(m_),np.ones(nj)]
    M=coo_matrix((np.concatenate(v),(np.concatenate(r),np.concatenate(cc))),shape=(m_+ni+1,nj+m_)).tocsr(); lb=np.zeros(nj+m_); lb[nj-1]=1
    z=milp(np.concatenate([np.zeros(nj),-b[pj,pi]]),constraints=LinearConstraint(M,np.r_[np.full(m_+ni,-np.inf),n+1],np.r_[np.zeros(m_),np.ones(ni),n+1]),integrality=np.r_[np.ones(nj),np.zeros(m_)],bounds=Bounds(lb,1)); assert z.status==0
    x=np.where(z.x[:nj-1]>.5)[0]; return x,b[list(x)+[nj-1]].max(0).sum()
def reach(ids,G=te):
    TA=TT[ids]; HA=np.array([hj[i] if i<ns else hs[i-ns] for i in ids],dtype=object); q=np.where(HA[:,None]==C.hq.values.astype(object)[None,:],TA,9e5).min(0)[G.c.values]; return np.sqrt(q**2+G.w.values**2)+G.dep.values+P<G.out.values
mx=solve(True,19); al=solve(False,40); say('특수대응단 21 + 소방서 19',[len(mx),r1(100*reach(mx).mean()),r1(100*reach(mx)[te.out.values>=30].mean())]); say('263곳을 모두 후보로 한 40곳',[len(al),r1(100*reach(al).mean()),'특수대응단 포함',int((al>=ns).sum())])
# 5 전국 화재 순서 40곳, 기준 30분 방식
near=np.where(hj[:,None]==C.hq.values.astype(object)[None,:],TT[:ns],9e5).argmin(0); nb=np.bincount(near[tr.c.values],minlength=ns); say('전국 화재 많은 순 40곳',r1(100*reach(np.argsort(-nb)[:40]).mean())); say('기준 30분 방식 [전체, 30분 이상]',[r1(100*reach(PL['MCLP30']).mean()),r1(100*reach(PL['MCLP30'])[te.out.values>=30].mean())])
say('거점이 센터와 한자리인 화재 %',r1(100*(np.where(hj[N][:,None]==C.hq.values.astype(object)[None,:],TT[N],9e5).min(0)[te.c.values]<.3).mean()))
json.dump(OUT,open('ext8.json','w'),ensure_ascii=False,indent=1)
