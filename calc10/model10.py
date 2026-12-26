"""논문 계산 기록. 실제로 돌린 칸을 순서대로 모은 것이라 확인용 출력도 들어 있다.
화재-구조활동 대조(1~4칸) → 주행시간 보정 → 출동 계산기 → 거점 탐색 → 본문 수치(allnum). 결과: out10.json, plans10.json, curve10.json"""

# ---- 69 ----
import pandas as pd,numpy as np,re,os
B='/home/claude/kspaiw27/데이터/'
def rd(p):
    for e in ('utf-8-sig','cp949'):
        try: return pd.read_csv(p,encoding=e,dtype=str,low_memory=False)
        except UnicodeDecodeError: pass
A=rd(B+'raw_v6/15155635.csv'); H=rd(B+'raw_v6/15163122.csv'); Rk=rd(B+'raw/15062386.csv')
f21=rd(B+'raw_v6/f2123.csv'); f24=rd(B+'raw_v6/f2024.csv')
for n,d in dict(A=A,H=H,R=Rk,f21=f21,f24=f24).items():
    print(n,d.shape); print(list(d.columns)); print(d.iloc[0].to_dict()); print()
print(Rk[Rk.columns[8]].value_counts().head(30)); print(A['접수일시'].min(),A['접수일시'].max())

# ---- 70 ----
nz=lambda s:s.fillna('').astype(str).str.strip()
def sido(s): return nz(s).str.replace('강원도','강원특별자치도').str.replace('전라북도','전북특별자치도')
def hh(d,a,b): return pd.to_datetime(nz(d[a])+' '+nz(d[b]).str[:5],errors='coerce')
RS={}
for y in range(2021,2026):
    r=Rk if y==2025 else rd(B+f'raw_v6/r{y}.csv')
    r=r[nz(r['사고원인'])=='화재'].copy()
    r['t']=hh(r,'신고년월일','신고시각'); r['d']=hh(r,'출동년월일','출동시각'); r['sd']=sido(r['발생장소_시']); r['gu']=nz(r['발생장소_구']); r['dong']=nz(r['발생장소_동'])
    RS[y]=r[['t','d','sd','gu','dong','사고원인코드명_사고종별']]; print(y,len(r),r.t.isna().sum(),(r.dong=='').mean())
# 화재 상세를 한 표로
f21c=f21.rename(columns=lambda c:re.sub(r'\((km|섭씨|천원)\)','',c)); f24c=f24.rename(columns=lambda c:re.sub(r'\((km|섭씨|천원)\)','',c))
F=pd.concat([f21c,f24c,A],ignore_index=True)
for c in ['접수일시','출동일시','도착일시','초진일시','완진일시']: F[c]=pd.to_datetime(F[c].astype(str).str[:16],format='%Y-%m-%d %H:%M',errors='coerce')
F['yr']=F['접수일시'].dt.year; print(F.groupby('yr').size().to_dict())
F=F[nz(F['화재유형'])=='건축,구조물'].copy(); F['sd']=sido(F['시도']); F['gu']=nz(F['시군구']); print('건축물',F.groupby('yr').size().to_dict())
for c in ['소방서거리','119안전센터거리','119지역대거리']: 
    F[c]=pd.to_numeric(F[c],errors='coerce'); print(c,F.groupby('yr')[c].describe().round(2).to_string())
# 시군구 이름 대조
g1=set(zip(F.sd,F.gu)); g2=set(zip(RS[2025].sd,RS[2025].gu)); print(len(g1),len(g2),sorted(g1-g2)[:40]); print(sorted(g2-g1)[:40])

# ---- 71 ----
def ng(sd,gu):
    gu=gu.str.replace(' ','',regex=False); gu=gu.where(sd!='세종특별자치시','세종'); return gu
F['gk']=ng(F.sd,F.gu); m=(F.gu=='군위군'); F.loc[m,'sd']='대구광역시'; F['sd2']=F.sd
F=F.reset_index(drop=True); F['id']=F.index
R_=pd.concat([RS[y] for y in RS],ignore_index=True); R_['gk']=ng(R_.sd,R_.gu); R_.loc[R_.gu=='군위군','sd']='대구광역시'
R_=R_[(R_.dong!='')&R_.t.notna()]
b=[]
for k in (0,-1,1,-2,2):
    x=R_.copy(); x['key']=x.t+pd.Timedelta(minutes=k); x['dt']=abs(k); b.append(x[['key','sd','gk','dong','d','dt','사고원인코드명_사고종별']])
b=pd.concat(b); q=F[['id','접수일시','출동일시','sd','gk']].merge(b,left_on=['접수일시','sd','gk'],right_on=['key','sd','gk'])
q['bd']=(q['사고원인코드명_사고종별'].fillna('').str.contains('건축')).astype(int); q['ddt']=(q.d-q['출동일시']).abs().dt.total_seconds()/60
# 화재마다: 접수시각 차가 가장 작은 기록만 → 그 안의 동이 하나인가
q['mn']=q.groupby('id').dt.transform('min'); z=q[q.dt==q.mn]
g=z.groupby('id').agg(nd=('dong','nunique'),dong=('dong','first'),dt=('dt','first'),k=('dong','size'),bd=('bd','max'))
F=F.drop(columns=[c for c in ('nd','dong','dt','k','bd') if c in F]).merge(g,left_on='id',right_index=True,how='left')
print('연결률(하나로 정해짐)',(F.nd==1).groupby(F.yr).mean().round(3).to_dict()); print('둘 이상',(F.nd>1).groupby(F.yr).mean().round(3).to_dict()); print(F[F.nd==1].groupby('yr').dt.value_counts(normalize=True).round(3).to_string())
# 두 건 이상이면 ‘건축’ 종별만으로 다시
q2=z[z.id.isin(F.id[F.nd>1])]; q3=q2[q2.bd==1].groupby('id').dong.agg(['nunique','first']); one=q3[q3['nunique']==1]; print('다시 하나로',len(one),'/',(F.nd>1).sum())
F['how']=np.where(F.nd==1,'하나',''); i=F.id.isin(one.index); F.loc[i,'dong']=F.id[i].map(one['first']); F.loc[i,'how']='건축종별'
F.loc[F.how=='','dong']=None
# 우연 일치 정도: 시각을 하루 밀어 같은 방법으로 연결되는 비율
f2=F[['id','접수일시','sd','gk','yr']].copy(); f2['접수일시']+=pd.Timedelta(days=1); fk=f2.merge(b[b.dt==0],left_on=['접수일시','sd','gk'],right_on=['key','sd','gk']); print('하루 민 우연 일치율(±0분)',round(fk.id.nunique()/len(F),4)); fk=f2.merge(b,left_on=['접수일시','sd','gk'],right_on=['key','sd','gk']); print('±2분',round(fk.id.nunique()/len(F),4))
F.to_pickle(os.environ.get('CS_WORKDIR','.')+'/.cache/F.pkl') if os.path.isdir(os.environ.get('CS_WORKDIR','.')+'/.cache') else (os.makedirs(os.environ['CS_WORKDIR']+'/.cache'),F.to_pickle(os.environ['CS_WORKDIR']+'/.cache/F.pkl'))
print((F.how!='').groupby(F.yr).mean())

# ---- 72 ----
E=pd.read_csv(B+'emd_points.csv'); print(E.how.value_counts().to_dict()); 
E['sd']=sido(E.sido).values; E['gk']=ng(E.sd,nz(E.gu))
U=F[F.how!=''].groupby(['sd','gk','dong']).size().rename('n').reset_index(); print('읍면동',len(U),'화재',U.n.sum())
m=U.merge(E[['sd','gk','emd','lat','lon']],left_on=['sd','gk','dong'],right_on=['sd','gk','emd'],how='left'); print('기존 좌표',m.lat.notna().sum(),m.n[m.lat.notna()].sum())
print(open(B+'emd_geo2.py').read()[:3300]); print(open(B+'raw/mdis_admin_centroid.tsv').read()[:600])
print(m[m.lat.isna()].sort_values('n',ascending=False).head(30).to_string())
import json
gj=json.load(open(B+'bnd/skorea-submunicipalities-2018-geo.json')); print(len(gj['features']),gj['features'][0]['properties'])

# ---- 73 ----
from collections import defaultdict
try:
    from pyproj import Transformer; ok_=1
except Exception as e: ok_=0; print(e)
A_=pd.read_csv(B+'raw/mdis_admin_centroid.tsv',sep='\t'); 
def tm(X,Y):  # EPSG:5179 역변환(GRS80, 중부원점 38N 127.5E, k .9996, 1000000/2000000)
    a=6378137.;f=1/298.257222101;e2=2*f-f*f;k=.9996;ep=e2/(1-e2);p0=np.radians(38)
    Mf=lambda p:a*((1-e2/4-3*e2**2/64-5*e2**3/256)*p-(3*e2/8+3*e2**2/32+45*e2**3/1024)*np.sin(2*p)+(15*e2**2/256+45*e2**3/1024)*np.sin(4*p)-(35*e2**3/3072)*np.sin(6*p))
    M=Mf(p0)+(Y-2e6)/k; mu=M/(a*(1-e2/4-3*e2**2/64-5*e2**3/256)); e1=(1-np.sqrt(1-e2))/(1+np.sqrt(1-e2))
    p=mu+(3*e1/2-27*e1**3/32)*np.sin(2*mu)+(21*e1**2/16-55*e1**4/32)*np.sin(4*mu)+(151*e1**3/96)*np.sin(6*mu)
    C1=ep*np.cos(p)**2;T1=np.tan(p)**2;N1=a/np.sqrt(1-e2*np.sin(p)**2);R1=a*(1-e2)/(1-e2*np.sin(p)**2)**1.5;D=(X-1e6)/(N1*k)
    la=p-(N1*np.tan(p)/R1)*(D**2/2-(5+3*T1+10*C1-4*C1**2-9*ep)*D**4/24+(61+90*T1+298*C1+45*T1**2-252*ep-3*C1**2)*D**6/720)
    lo=np.radians(127.5)+(D-(1+2*T1+C1)*D**3/6+(5-2*C1+28*T1-3*C1**2+8*ep+24*T1**2)*D**5/120)/np.cos(p); return np.degrees(la),np.degrees(lo)
A_['lat'],A_['lon']=tm(A_.X.values.astype(float),A_.Y.values.astype(float)); print(A_[['ADMNM','lat','lon']].head(3))
P=A_.ADMNM.astype(str).str.split(' '); A_['sd']=sido(P.str[0]); A_['last']=P.str[-1]; A_['mid']=P.apply(lambda p:''.join(p[1:-1]))
base=lambda s:re.sub(r'제?\d+([.·,]\d+)*(동|가)$',r'\2',s)
A_['b']=A_['last'].map(base); 
A_.loc[A_.sd=='세종특별자치시','mid']='세종'
sg=A_[P.str.len()==2]; idx=defaultdict(list)
for r in A_[A_.mid!=''].itertuples(): 
    idx[(r.sd,r.mid,r.last)].append((r.lat,r.lon)); 
    if r.b!=r.last: idx[(r.sd,r.mid,r.b)].append((r.lat,r.lon))
rows=[]
for r in U.itertuples():
    c=idx.get((r.sd,r.gk,r.dong)) or idx.get((r.sd,r.gk,base(r.dong)))
    rows.append((np.mean([x[0] for x in c]),np.mean([x[1] for x in c]),'행정동',len(c),1.5*0) if c else (np.nan,np.nan,'',0,0))
U[['lat','lon','src','nc','_']]=rows
print('행정동으로',(U.src!='').sum(),U.n[U.src!=''].sum()/U.n.sum()); rest=U[U.src=='']; print('남음',len(rest),rest.n.sum()); print(rest.sort_values('n',ascending=False).head(15)[['sd','gk','dong','n']].to_string())
gc=json.load(open(B+'geocache.json')); print(len(gc),list(gc.items())[:3])
U.to_pickle(os.environ['CS_WORKDIR']+'/.cache/U.pkl'); print(os.environ['CS_WORKDIR'])

# ---- 76 ----
import io,contextlib,sys
sys.path.insert(0,V9); NS={'__name__':'b9'}; os.chdir(V9)
with contextlib.redirect_stdout(io.StringIO()) as so: exec(open('base9.py').read(),NS)
G=NS['G'].copy(); print(so.getvalue()[-300:]); print(len(G),G.columns.tolist(),G.groupby('yr').ok.agg(['size','sum']))
C9=NS['C']; G=G.reset_index(drop=True); G['st']=nz(C9.st).values[G.c.values]; G['cen']=nz(C9.cen).values[G.c.values]
F['st']=nz(F['소방서']); F['cen']=nz(F['119안전센터'])
for k,c in (('crew','도착일시'),('out','완진일시'),('ctl','초진일시'),('dep','출동일시')): F[k]=(F[c]-F['접수일시']).dt.total_seconds()/60
K_=['t','st','cen','crew','out']; Fx=F.rename(columns={'접수일시':'t'}); Fx['n']=Fx.groupby(K_).cumcount(); G['t']=G.t.dt.floor('min'); G['n']=G.groupby(K_).cumcount()
keep=['소방서거리','119안전센터거리','sd','gk','dong','how','건물층수(지상)','건물층수(지하)','발화층','바닥면적(제곱미터)','연면적(제곱미터)','장소대분류','장소중분류','장소소분류','ctl','건물구조조']
L=G.drop(columns=[c for c in keep if c in G]).merge(Fx[K_+['n']+keep],on=K_+['n'],how='left'); assert len(L)==len(G)
print('상세 연결률',L.sd.notna().groupby(L.yr).mean().round(3).to_dict()); print('읍면동 있음',(L.how.fillna('')!='').groupby(L.yr).mean().round(3).to_dict()); ok=L.ok.astype(bool); print('평가 대상 가운데',(L.how.fillna('')!='')[ok].groupby(L.yr[ok]).mean().round(3).to_dict())
L.to_pickle(os.environ['CS_WORKDIR']+'/.cache/L.pkl')
for c in ['건물층수(지상)','발화층','바닥면적(제곱미터)','ctl']: print(c,pd.to_numeric(L[c],errors='coerce')[L.yr==2025].describe().round(1).to_dict())

# ---- 77 ----
V10=B+'v10/'; U=pd.read_pickle(os.environ['CS_WORKDIR']+'/.cache/U.pkl').reset_index(drop=True)
key={k:i for i,k in enumerate(zip(U.sd,U.gk,U.dong))}; L['g']=[key.get(k,-1) if h in ('하나','건축종별') else -1 for k,h in zip(zip(L.sd,L.gk,L.dong),L.how)]
hq=C9.hq.values.astype(object); L['hq']=hq[L.c.values]
S=NS['S'];SP=NS['SP']; src=pd.concat([pd.DataFrame(dict(kind='S',hq=S['본부'],lat=S.lat,lon=S.lon)),pd.DataFrame(dict(kind='P',hq=SP['본부'],lat=SP.lat,lon=SP.lon)),pd.DataFrame(dict(kind='C',hq=C9.hq,lat=C9.lat,lon=C9.lon))],ignore_index=True)
src.to_csv(V10+'src.csv',index=False); print(len(src),src.kind.value_counts().to_dict())
gh=L[L.g>=0].groupby(['g','hq']).size().rename('n').reset_index(); gh=gh[gh.n>=1]; gh.to_csv(V10+'dong_hq.csv',index=False); U.assign(i=U.index).to_csv(V10+'dong.csv',index=False); print(len(gh),gh.g.nunique(), (L.g>=0).mean())
n=[(h,int((src.hq==h).sum()),int((gh.hq==h).sum())) for h in src.hq.unique()]; print(n,sum(a*b for _,a,b in n)/2500)

# ---- 79 ----
z=np.load(V10+'od.npz'); T,K=z['T'],z['K']; nS=len(S);nP=len(SP); offC=nS+nP
stn=nz(S['소방서']).values; sidx={}
for j,(h,s) in enumerate(zip(S['본부'],stn)): sidx[(h,s)]=j
L['own']=[sidx.get((h,s),-1) for h,s in zip(L.hq,L.st)]; print('관할 소방서 찾음',(L.own>=0).mean())
q=L[L.g>=0].copy(); q['Tc']=T[offC+q.c.values,q.g.values]; q['Kc']=K[offC+q.c.values,q.g.values]; q['Ks']=np.where(q.own>=0,K[q.own.clip(0).values,q.g.values],np.nan); q['Ts']=np.where(q.own>=0,T[q.own.clip(0).values,q.g.values],np.nan)
q=q[q.Tc.notna()]; print(len(q)); q['rs']=pd.to_numeric(q['소방서거리'],errors='coerce'); q['rc']=pd.to_numeric(q['119안전센터거리'],errors='coerce')
# 기록된 거리와 비교: 새 방식(읍면동 도로 km)과 옛 어림(√)
KC=NS['TT']; h=q[(q.rs>0)&(q.rs<80)&q.Ks.notna()]
print('소방서→현장 기록 km vs 도로 km(읍면동): 상관',np.corrcoef(h.rs,h.Ks)[0,1].round(3),'순위',h.rs.corr(h.Ks,method='spearman').round(3),'절대차 중앙',np.median(abs(h.rs-h.Ks)).round(2)); a=np.hypot(NS['TT'][h.own.values,h.c.values],h.w); print('기록 km vs √어림(분): 순위상관',h.rs.corr(pd.Series(a,h.index),method='spearman').round(3),' / 새 Ts(분)',h.rs.corr(h.Ts,method='spearman').round(3))
v=q[(q.w>0)&(q.w<=60)]; b=[0,1,2,3,4,5,6,8,10,12,15,20,25,30,45]; v['b']=pd.cut(v.Tc,b); print(v.groupby('b',observed=True).agg(n=('w','size'),T=('Tc','mean'),w=('w','mean'),med=('w','median'),sd=('w','std')).round(2).to_string())
v['hr']=v.t.dt.hour; v['r']=v.w/v.Tc.clip(lower=1); print(v[v.Tc.between(4,15)].groupby('hr').r.median().round(2).to_dict())

# ---- 80 ----
metro=lambda h:h.startswith(('서울','부산','대구','인천','대전','울산','세종')) # 특별·광역시
def spd(h,kind='C'):  # 본부 안 안전센터→읍면동: 거리별 OSRM 분 (중앙값)
    a=np.where(src.hq.values==h)[0]; t=T[a].ravel(); k=K[a].ravel(); m=np.isfinite(t)&(k>.2)&(k<120); return k[m],t[m]
kb=np.array([.3,.7,1,1.5,2,3,4,5,7,10,14,20,28,40,60,90]); OT={}
for h in HQ if 'HQ' in globals() else NS['HQ']:
    k,t=spd(h); x=[];y=[]
    for lo,hi in zip(kb,kb[1:]):
        m=(k>=lo)&(k<hi)
        if m.sum()>=20: x.append(k[m].mean()); y.append(np.mean(t[m]))
    OT[h]=(np.array(x),np.array(y))
HQ=NS['HQ']
def osrm_of_km(h,km):
    x,y=OT[h]; r=np.where(km<x[0],km/x[0]*y[0],np.interp(km,x,y)); return np.where(km>x[-1],y[-1]*km/x[-1],r)
D4=L[(L.yr==2024)].copy(); D4['rc']=pd.to_numeric(D4['119안전센터거리'],errors='coerce'); D4['rs']=pd.to_numeric(D4['소방서거리'],errors='coerce')
Kz=Fx.set_index(K_+['n'])['119지역대거리']; D4=D4.merge(Fx[K_+['n','119지역대거리']],on=K_+['n'],how='left'); D4['kz']=pd.to_numeric(D4['119지역대거리'],errors='coerce').fillna(0)
u=D4[(D4.kz==0)&(D4.rc>0)&(D4.rc<60)&(D4.w>0)&(D4.w<=60)&(D4.rc<=D4.rs)].copy(); u['To']=np.concatenate([osrm_of_km(h,g_.rc.values) for h,g_ in u.groupby('hq')])[np.argsort(np.concatenate([g_.index.values for h,g_ in u.groupby('hq')]))] if True else 0
u['m']=u.hq.map(metro); tb=[0,2,3,4,5,6,8,10,13,17,22,30,60]; PHI={}
def fit(d):
    o={}
    for nm,g_ in (('시',d[d.m]),('도',d[~d.m])):
        c=pd.cut(g_.To,tb); a=g_.groupby(c,observed=True).agg(n=('w','size'),x=('To','mean'),w=('w','mean'),md=('w','median')); a=a[a.n>=25]; a['f']=a.w/a.x; o[nm]=a
    return o
PHI=fit(u); [print(k,'\n',v.round(2).to_string()) for k,v in PHI.items()]
def g_time(T_,m,P=None):
    P=P or PHI; a=P['시' if m else '도']; T_=np.asarray(T_,float); w=np.interp(T_,a.x.values,a.w.values); w=np.where(T_<a.x.values[0],a.w.values[0]*np.clip(T_/a.x.values[0],.55,1),w); return np.where(T_>a.x.values[-1],T_*a.f.values[-1],w)
# 교차검증: 짝·홀 번째로 나눠 맞추고 다른 쪽에서 평가
r=np.arange(len(u))%2; e=[]
for s in (0,1):
    P=fit(u[r==s]); t_=u[r!=s]; p=np.where(t_.m,g_time(t_.To,True,P),g_time(t_.To,False,P)); e.append((np.mean(p-t_.w),np.mean(abs(p-t_.w)),np.mean(abs(t_.To-t_.w)),np.std(np.log(t_.w/p))))
print(len(u),'교차검증 [치우침, 평균절대오차, 보정 전 절대오차, 로그잔차sd]',np.round(np.mean(e,0),2))

# ---- 81 ----
def calib():
    global T,K,OT,PHI,u
    z=np.load(V10+'od.npz'); T,K=z['T'],z['K']; OT={}
    for h in list(HQ)+['all']:
        a=np.arange(len(src)) if h=='all' else np.where(src.hq.values==h)[0]; t=T[a].ravel(); k=K[a].ravel(); m=np.isfinite(t)&(k>.2)&(k<120); k,t=k[m],t[m]; x=[];y=[]
        for lo,hi in zip(kb,kb[1:]):
            q_=(k>=lo)&(k<hi)
            if q_.sum()>=20: x.append(k[q_].mean()); y.append(t[q_].mean())
        OT[h]=(np.array(x),np.array(y))
    for h in HQ:
        if len(OT[h][0])<5: OT[h]=OT['all']
HQ=NS['HQ']; calib()
def osrm_of_km(h,km):
    x,y=OT[h]; r=np.where(km<x[0],km/x[0]*y[0],np.interp(km,x,y)); return np.where(km>x[-1],y[-1]*km/x[-1],r)
D4=L[L.yr==2024].copy(); D4['rc']=pd.to_numeric(D4['119안전센터거리'],errors='coerce'); D4['rs']=pd.to_numeric(D4['소방서거리'],errors='coerce')
D4=D4.merge(Fx[K_+['n','119지역대거리']],on=K_+['n'],how='left'); D4['kz']=pd.to_numeric(D4['119지역대거리'],errors='coerce').fillna(0)
u=D4[(D4.kz==0)&(D4.rc>0)&(D4.rc<60)&(D4.w>0)&(D4.w<=60)&(D4.rc<=D4.rs)].reset_index(drop=True); u['To']=0.
for h,g_ in u.groupby('hq'): u.loc[g_.index,'To']=osrm_of_km(h,g_.rc.values)
u['m']=u.hq.map(metro); tb=[0,2,3,4,5,6,8,10,13,17,22,30,60]
def fit(d):
    o={}
    for nm,g_ in (('시',d[d.m]),('도',d[~d.m])):
        a=g_.groupby(pd.cut(g_.To,tb),observed=True).agg(n=('w','size'),x=('To','mean'),w=('w','mean'),md=('w','median')); a=a[a.n>=25]; a['f']=a.w/a.x; o[nm]=a
    return o
PHI=fit(u); [print(k,'\n',v.round(2).to_string()) for k,v in PHI.items()]
def g_time(T_,m,P=None):
    a=(P or PHI)['시' if m else '도']; T_=np.asarray(T_,float); w=np.interp(T_,a.x.values,a.w.values); w=np.where(T_<a.x.values[0],a.w.values[0]*np.clip(T_/a.x.values[0],.55,1),w); return np.where(T_>a.x.values[-1],T_*a.f.values[-1],w)
r=np.arange(len(u))%2; e=[]
for s in (0,1):
    P=fit(u[r==s]); t_=u[r!=s]; p=np.where(t_.m,g_time(t_.To,True,P),g_time(t_.To,False,P)); e.append((np.mean(p-t_.w),np.mean(abs(p-t_.w)),np.mean(abs(t_.To-t_.w)),np.std(np.log(t_.w/p))))
print(len(u),'교차검증 [치우침, 평균절대오차, 보정 전 절대오차, 로그잔차sd]',np.round(np.mean(e,0),2))
u['hr']=u.t.dt.hour; p=np.where(u.m,g_time(u.To,True),g_time(u.To,False)); u['res']=u.w/p; print('시각대별 배율',u.groupby(u.hr//3*3).res.mean().round(3).to_dict()); print('본부별',u.groupby('hq').res.mean().round(2).to_dict())

# ---- 82 ----
import subprocess,ctypes
open(V10+'sim10.c','w').write(r'''/* 신고 순서대로 처리. 로봇은 차에 실려 소방대와 함께 떠난다.
 X: 로봇 r × 읍면동 g 주행분(보정, 못 가면 9e5) · mu: 화재별 배율(본부·시각) · ov: 관할 소방서에서 갈 때의 주행분(기록 거리, 없으면 -1) · base: 로봇의 소방서 번호
 배정은 예상 주행분(X*mu)으로, 도착은 여기에 화재별 흔들림 z를 곱해 정한다. lim: 편도 한도(관할 안은 늘 간다), only: 관할만 */
#include <stdlib.h>
int sim(int n,const double*t,const int*g,const double*mu,const double*ov,const double*z,const int*own,const double*dp,const double*cr,const double*e,const unsigned char*ok,int m,const int*base,int ng,const double*X,double q,double lag,double lim,double rest,double*arr,double*ent,int*who,int*stat){
 double fr[512]; for(int r=0;r<m;r++)fr[r]=-1e18; int hit=0,go=0,no=0,early=0;
 for(int i=0;i<n;i++){ if(arr){arr[i]=1e9;ent[i]=1e9;who[i]=-1;}
  double s=dp[i]+lag,E=e[i]<0?0:(e[i]>2880?2880:e[i]),bd=1e18;int b=-1;
  for(int r=0;r<m;r++){ if(fr[r]>t[i]+s)continue; double x=X[(long)r*ng+g[i]]; if(x>=9e5)continue; int o=base[r]==own[i]; x*=mu[i]; if(o&&ov[i]>=0)x=ov[i]; if(!o&&x>lim)continue; if(x<bd){bd=x;b=r;} }
  if(b<0){no++;continue;} go++; double d=bd*z[i],a=s+d,in=a+q,rem=E-s;
  if(arr){arr[i]=a;ent[i]=in;who[i]=b;}
  if(ok[i]&&in<E){hit++; if(in<=cr[i]+10)early++; fr[b]=t[i]+E+d+rest;}
  else fr[b]=t[i]+(E>s?E:s)+(rem>0?(rem<d?rem:d):0); }
 stat[0]=go;stat[1]=no;stat[2]=early; return hit; }
''')
print(subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',V10+'sim10.so',V10+'sim10.c'],capture_output=True,text=True).stderr)
def setup(seed=0):
    """읍면동이 없는 화재는 같은 안전센터에서 알려진 화재의 읍면동을 하나 뽑아 준다"""
    global X_,Q_,SL
    SL=ctypes.CDLL(V10+'sim10.so').sim; rg=np.random.default_rng(seed); has=np.isfinite(T[:offC]).any(0); g=np.where((L.g>=0)&has[L.g.clip(0)],L.g,-1); pool={c:v.values for c,v in pd.Series(g[g>=0],index=L.c.values[g>=0]).groupby(level=0)}; hp={c:v.values for c,v in pd.Series(g[g>=0],index=L.hq.values[g>=0]).groupby(level=0)}
    mi=np.where(g<0)[0]; g2=g.copy(); cc=L.c.values; hv=L.hq.values
    for i in mi: p=pool.get(cc[i]); p=p if p is not None and len(p) else hp[hv[i]]; g2[i]=p[rg.integers(len(p))]
    return g2,g>=0
hf=u.groupby('hq').res.agg(['mean','size']); hf=1+(hf['mean']-1)*hf['size']/(hf['size']+100); bf=u.groupby(u.hr//3).res.mean(); bf=bf/ (u.res.mean())
def buildX():
    n=offC; X=np.full((n,T.shape[1]),9e5); A=PHI['시'];Bb=PHI['도']; xm=A.x.values[-1]
    for h in HQ:
        a=np.where(src.hq.values[:n]==h)[0]; t=T[a].astype(float); m=metro(h); v=g_time(np.nan_to_num(t,nan=1),m)
        if m: v=np.where(t>xm,A.w.values[-1]*g_time(np.nan_to_num(t,nan=1),False)/g_time(xm,False),v)
        X[a]=np.where(np.isfinite(t),v,9e5)
    return X
rs=pd.to_numeric(L['소방서거리'],errors='coerce').values; mu=(hf.reindex(L.hq).fillna(1).values*bf.reindex(L.t.dt.hour//3).values).astype(float)
def buildOV():
    ov=np.full(len(L),-1.); 
    for h in HQ:
        i=np.where((L.hq.values==h)&(rs>0)&(rs<=60)&(L.own.values>=0))[0]; to=osrm_of_km(h,rs[i]); ov[i]=g_time(to,metro(h))*mu[i]
    return ov
X_=buildX(); OV=buildOV(); print('관할 소방서 기록 거리 있음',(OV>=0).mean().round(3)); gg,known=setup(0)
db=lambda a:np.ascontiguousarray(a,float); i4=lambda a:np.ascontiguousarray(a,np.int32); ptr=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def pk(mask,g=None,z=None):
    i=np.where(mask)[0]; i=i[np.argsort(L.t.values[i],kind='stable')]; q=L.iloc[i]; g=gg if g is None else g
    return dict(i=i,n=len(i),t=db((q.t-pd.Timestamp('2021-01-01')).dt.total_seconds()/60),g=i4(g[i]),mu=db(mu[i]),ov=db(OV[i]),z=db(np.ones(len(i)) if z is None else z[i]),own=i4(q.own),dp=db(q.dep),cr=db(np.maximum(q.crew,q.dep)),e=db(q.out),ok=np.ascontiguousarray(q.ok.values.astype(np.uint8)),den=int(q.ok.sum()))
def S10(p,rows,q=5,lag=0,lim=1e9,rest=120,full=False,f=1.,z=None):
    rows=np.asarray(rows); X=db(np.where(X_[rows]>=9e5,9e5,X_[rows]*f)); b=i4(rows); st=np.zeros(3,np.int32); A=E=W=None
    if full: A,E,W=np.zeros(p['n']),np.zeros(p['n']),np.zeros(p['n'],np.int32)
    P_=lambda a:ptr(a) if full else None; ov=p['ov'] if f==1 else db(np.where(p['ov']>=0,p['ov']*f,-1)); zz=p['z'] if z is None else db(z)
    h=SL(p['n'],ptr(p['t']),ptr(p['g']),ptr(p['mu']),ptr(ov),ptr(zz),ptr(p['own']),ptr(p['dp']),ptr(p['cr']),ptr(p['e']),ptr(p['ok']),len(rows),ptr(b),X_.shape[1],ptr(X),ctypes.c_double(q),ctypes.c_double(lag),ctypes.c_double(lim),ctypes.c_double(rest),P_(A),P_(E),P_(W),ptr(st))
    return (h,st,A,E,W) if full else (h,st[2],st[0],st[1])
p25=pk(L.yr.values==2025); PL=np.load(V9+'plans9.npz'); PB9=np.load(V9+'plans9b.npz'); pc=lambda r,p=p25:[round(100*r[0]/p['den'],1),round(100*r[1]/p['den'],1),round(r[2]/365/40,2)]
print('시험(좌표 일부만): 제안',pc(S10(p25,PL['새'])),'특수',pc(S10(p25,PL['특수40'])),'기존',pc(S10(p25,PL['기존'])),'10분',pc(S10(p25,PL['새'],lim=10)))

# ---- 87 ----
okb=L.ok.astype(bool).values; crw=np.maximum(L.crew.values,L.dep.values); med=float(np.median((L.out-L.crew)[okb])); 
EE=np.where(okb,L.out.values,np.where((L.out.values>2880)&~L.self.astype(bool).values,crw+med,np.minimum(np.maximum(L.out.values,0),crw)))
print('평가 화재의 도착 후 완진 중앙',med,'바뀐 기록',int((EE!=np.clip(L.out.values,0,2880)).sum()))
_pk=pk if 'pk0' not in globals() else pk0; pk0=_pk
def pk(mask,g=None,z=None):
    p=pk0(mask,g,z); p['e']=db(EE[p['i']]); return p
old=p25; p25=pk(L.yr.values==2025)
for k,x in plans.items(): print(k,'전',pc(S10(old,x)),'후',pc(S10(p25,x)))
s_=open(V10+'export10.py').read(); s_=s_.replace("out=I(q.out.clip(0,2880))","out=I(np.clip(EE[p['i']],0,2880))").replace("o=q.out.values;","o=EE[p['i']];"); open(V10+'export10.py','w').write(s_); exec(s_); ug=export(plans)
chk={k:[int(v) for v in S10(p25,x)[:3]] for k,x in plans.items()}; chk['new10']=[int(v) for v in S10(p25,plans['new'],lim=10)[:3]]; chk['new_q3_lag4']=[int(v) for v in S10(p25,plans['new'],q=3,lag=4)[:3]]; json.dump(chk,open(APP+'check.json','w'))

# ---- 88 ----
import time
from concurrent.futures import ThreadPoolExecutor
ST={h:np.where((src.hq.values==h)&(src.kind.values=='S'))[0] for h in HQ}; SPx={h:np.where((src.hq.values==h)&(src.kind.values=='P'))[0] for h in HQ}
def search10(mask,nmax,seeds=(),g=None,**k):
    """본부별 1..n대의 최선 거점: 앞 해에 한 곳 더하기와 주어진 배치에서 출발해 자리바꿈. 평가 = 완진 전 도달 수"""
    hqv=L.hq.values
    def one(h):
        J=ST[h]; p=pk(mask&(hqv==h),g); R={}; prev=[]; memo={}
        def v(s):
            s=tuple(sorted(s)); 
            if s not in memo: memo[s]=S10(p,s,**k)[0]
            return memo[s]
        for n in range(1,min(nmax,len(J))+1):
            c=[max(([*prev,j] for j in J if j not in prev),key=v)]+[list(z) for z in ([j for j in s if j in set(J)] for s in seeds) if len(z)==n and len(set(z))==n]; best=None
            for s in c:
                s=list(s); z=v(s); go=n<len(J)
                while go:
                    go=False; b=max(((v(s[:i]+s[i+1:]+[j]),i,j) for i in range(n) for j in J if j not in s),key=lambda q:q[0])
                    if b[0]>z: z=b[0]; s=s[:b[1]]+s[b[1]+1:]+[b[2]]; go=True
                if best is None or z>best[0]: best=(z,s)
            prev=best[1]; R[n]=(np.array(sorted(best[1])),best[0])
        return h,R
    with ThreadPoolExecutor(2) as ex: return dict(ex.map(one,HQ))
def alloc10(R,p=40,nmin=1):
    s={0:(0,{})}
    for h in HQ:
        ne={}
        for u_,(v,pl) in s.items():
            for n in R[h]:
                if n>=min(nmin if isinstance(nmin,int) else nmin.get(h,1),max(R[h])) and u_+n<=p and v+R[h][n][1]>ne.get(u_+n,(-1,))[0]: ne[u_+n]=(v+R[h][n][1],{**pl,h:n})
        s=ne
    k=max(s) if p not in s else p
    return np.sort(np.concatenate([R[h][n][0] for h,n in s[k][1].items()])),s[k][1]
def spec10(mask,p40=40,g=None,**k):
    V={}; hqv=L.hq.values
    for h in HQ:
        p=pk(mask&(hqv==h),g); m=len(SPx[h]); V[h]={n:(np.resize(SPx[h],n),S10(p,np.resize(SPx[h],n),**k)[0]) for n in range(m,m+10)}
    return alloc10({h:{n:V[h][n] for n in V[h]} for h in HQ},p40,nmin={h:len(SPx[h]) for h in HQ})
trn=(L.yr.values<=2024); t0=time.time(); RA=search10(trn,8,seeds=(PL['새'],PL['기존'])); B10,al=alloc10(RA); s10,sal=spec10(trn); print('초',round(time.time()-t0)); print('대수',al)
print('제안(새)',pc(S10(p25,B10)),'옛 제안',pc(S10(p25,PL['새'])),'특수',pc(S10(p25,s10)),'같은 곳',len(set(B10)&set(PL['새'])))

# ---- 89 ----
p_=np.where(u.m,g_time(u.To,True),g_time(u.To,False))*hf.reindex(u.hq).values*bf.reindex(u.hr//3).values; u['pr']=p_; u['lr']=np.log(u.w/p_)
bb=pd.cut(u.pr,[0,3.5,4.5,6,8,10,13,17,40]); tt=u.groupby(bb,observed=True).agg(n=('w','size'),pr=('pr','mean'),w=('w','mean'),sd=('lr','std')); tt['cv']=u.groupby(bb,observed=True).apply(lambda g:(g.w-g.pr).std()/g.pr.mean()); 
# 분 단위 반올림이 만드는 흔들림(표준편차 약 0.41분: 두 시각의 차)을 뺀 변동계수
tt['cv2']=np.sqrt(np.maximum((tt.cv*tt.pr)**2-2/12,0))/tt.pr; print(tt.round(3).to_string())
SG=(tt.pr.values,np.sqrt(np.log(1+tt.cv2.values**2)))
c=open(V10+'sim10.c').read(); c=c.replace('double rest,double*arr','double rest,int ns,const double*sx,const double*sy,double*arr').replace('double d=bd*z[i]','double d=bd; if(ns){double y=sy[ns-1]; if(bd<=sx[0])y=sy[0]; else for(int k=1;k<ns;k++)if(bd<=sx[k]){y=sy[k-1]+(sy[k]-sy[k-1])*(bd-sx[k-1])/(sx[k]-sx[k-1]);break;} d=bd*exp(y*z[i]-y*y/2);} double').replace('double a=s+d','a=s+d').replace('double ,a','double a'); 
c=c.replace('#include <stdlib.h>','#include <math.h>'); i=c.index('double d=bd;'); print(c[i-40:i+330])

# ---- 90 ----
c=c.replace('} double,a=s+d','} double a=s+d'); open(V10+'sim10b.c','w').write(c); print(subprocess.run(['gcc','-O3','-march=native','-shared','-fPIC','-o',V10+'sim10b.so',V10+'sim10b.c','-lm'],capture_output=True,text=True).stderr)
SB=ctypes.CDLL(V10+'sim10b.so').sim
def S10b(p,rows,Xm,z,ov=None,q=5,lag=0,lim=1e9,rest=120,full=False,noise=True):
    rows=np.asarray(rows); X=db(Xm[rows]); b=i4(rows); st=np.zeros(3,np.int32); A=E=W=None; sx,sy=db(SG[0]),db(SG[1])
    if full: A,E,W=np.zeros(p['n']),np.zeros(p['n']),np.zeros(p['n'],np.int32)
    P_=lambda a:ptr(a) if full else None; ov=p['ov'] if ov is None else db(ov); zz=db(z)
    h=SB(p['n'],ptr(p['t']),ptr(p['g']),ptr(p['mu']),ptr(ov),ptr(zz),ptr(p['own']),ptr(p['dp']),ptr(p['cr']),ptr(p['e']),ptr(p['ok']),len(rows),ptr(b),Xm.shape[1],ptr(X),ctypes.c_double(q),ctypes.c_double(lag),ctypes.c_double(lim),ctypes.c_double(rest),len(sx) if noise else 0,ptr(sx),ptr(sy),P_(A),P_(E),P_(W),ptr(st))
    return (h,st,A,E,W) if full else (h,st[2],st[0],st[1])
assert S10b(p25,B10,X_,np.zeros(p25['n']),noise=False)==S10(p25,B10)
def X_from(P):
    global PHI; sv=PHI; PHI=P; X=buildX(); PHI=sv; return X
def mc(plans,B=300,seed=1,qs=None,**k):
    rg=np.random.default_rng(seed); out={n:[] for n in plans}; m=L.yr.values==2025
    for b in range(B):
        g2,_=setup(seed*1000+b); p=pk(m,g2); us=u.iloc[rg.integers(0,len(u),len(u))]; X=X_from(fit(us)); z=rg.standard_normal(p['n'])
        for n,(r,kw) in plans.items(): out[n].append([100*a/p['den'] for a in S10b(p,r,X,z,**{**k,**kw})[:2]])
    return {n:np.array(v) for n,v in out.items()}
t0=time.time(); M_=mc({'제안':(B10,{}),'특수':(s10,{}),'제안10':(B10,{'lim':10})},B=20); print('초/회',(time.time()-t0)/20); print({n:(v.mean(0).round(1).tolist(),v.std(0).round(2).tolist()) for n,v in M_.items()})

# ---- 91 ----
def refresh():
    global X_,OV,gg,known,p25,p_all
    calib(); r_=u; 
    for h,g_ in u.groupby('hq'): u.loc[g_.index,'To']=osrm_of_km(h,g_.rc.values)
    global PHI; PHI=fit(u); pp=np.where(u.m,g_time(u.To,True),g_time(u.To,False)); u['res']=u.w/pp
    global hf,bf,mu; hf=u.groupby('hq').res.agg(['mean','size']); hf=1+(hf['mean']-1)*hf['size']/(hf['size']+100); bf=u.groupby(u.hr//3).res.mean(); bf=bf/u.res.mean(); mu=(hf.reindex(L.hq).fillna(1).values*bf.reindex(L.t.dt.hour//3).values).astype(float)
    X_=buildX(); OV=buildOV(); gg,known=setup(0); p25=pk(L.yr.values==2025); print('위치 확정',known[(L.yr.values==2025)&L.ok.astype(bool).values].mean().round(3),known.mean().round(3))
refresh(); RA=search10(trn,8,seeds=(PL['새'],PL['기존'],B10)); B10,al=alloc10(RA); s10,sal=spec10(trn); print('제안',pc(S10(p25,B10)),'특수',pc(S10(p25,s10)),'겹침',len(set(B10)&set(PL['새'])))
P=set(); 
for r in (B10,s10,PL['기존']): P|=set((int(a),int(b)) for a,b in pairs(r).index)
json.dump(sorted(P),open(V10+'pairs.json','w')); print(len(P))

# ---- 92 ----
code_all=r'''
def allnum(B=300):
    o={}; T0=time.time(); q5=L.iloc[p25['i']]; ok=p25['ok'].astype(bool); out=q5.out.values; cr=p25['cr']; ctl=num(q5['ctl']).values; hc=q5.hq.values; hasc=ok&np.isfinite(ctl)&(ctl>=0)&(ctl<=out)
    say=lambda k,v:(o.__setitem__(k,v),print(k,json.dumps(v,ensure_ascii=False,default=lambda x:x.item() if hasattr(x,'item') else str(x))[:900],round(time.time()-T0),flush=True))
    RN=search10(trn,16,seeds=(PL['새'],PL['기존'],B10)); new,al=alloc10(RN); sp_,sal=spec10(trn); say('대수',al); say('특수 대수',sal)
    # 기존 모형: c분 이내 화재 수 최대
    tr=L[trn&L.ok.astype(bool).values]; gt=gg[trn&L.ok.astype(bool).values]; hq_=tr.hq.values; M={}
    for c in (6,8,10,12,14,16,18,20,25):
        R={}
        for h in HQ:
            J=ST[h]; n_=np.bincount(gt[hq_==h],minlength=X_.shape[1]); K=np.where(n_>0)[0]; A=np.where(X_[np.ix_(J,K)]*hf.get(h,1)<=c,n_[K],0).astype(float); R[h]={n:(lambda x,z:(J[x],z))(*NS['pmed'](A,n)) for n in range(1,min(9,len(J))+1)}
        M[c]=alloc10(R)[0]
    mm={c:pc(S10(p25,x)) for c,x in M.items()}; say('기존 기준별',mm); cb=max(mm,key=lambda c:mm[c][0]); mcl=M[cb]; say('기존 기준',cb)
    # 관할만: 소방서마다 따로 센다
    vo={}; 
    for h in HQ:
        pt=pk(trn&(L.hq.values==h)); 
        for j in ST[h]: vo[j]=S10(pt,[j],lim=-1)[0]
    def own_plan(n):
        s=[max(ST[h],key=lambda j:vo[j]) for h in HQ]; r=sorted((j for j in vo if j not in s),key=lambda j:-vo[j]); return np.array(sorted(s+r[:n-len(s)]))
    cmd=own_plan(40); PLN={'특수대응단':(sp_,{}),'기존':(mcl,{}),'관할만':(cmd,{'lim':-1}),'제안≤10':(new,{'lim':10}),'제안≤15':(new,{'lim':15}),'제안≤20':(new,{'lim':20}),'제안≤40':(new,{'lim':40}),'제안':(new,{}),'전체':(np.arange(nS),{})}
    det={}
    def row(r,kw):
        h,st,A,E,W=S10(p25,r,full=True,**kw); hit=ok&(E<out); det_=dict(hit=hit,early=hit&(E<=cr+10),ctl=(E<ctl)&hasc,long=hit&(out>=60),A=A,W=W); l=ok&(out>=60)
        return det_,[round(st[0]/365/len(r),2)]+[round(v,1) for v in (100*(1-h/st[0]),100*det_['early'].sum()/ok.sum(),100*det_['ctl'].sum()/hasc.sum(),100*hit.sum()/ok.sum(),100*det_['long'].sum()/l.sum())]
    tb={}
    for k,(r,kw) in PLN.items(): det[k],tb[k]=row(r,kw)
    say('표[하루,헛걸음,10분내,초진전,완진전,1시간+]',tb); say('n',[int(ok.sum()),int(hasc.sum()),int((ok&(out>=60)).sum()),float(np.median(out[ok]))])
    def ci(a,b,m):
        z=(a.astype(float)-b)[m]; q=pd.DataFrame({'c':hc[m],'d':z}).groupby('c').d.agg(['sum','size']).values; rg=np.random.default_rng(8); k=rg.integers(0,len(q),(6000,len(q))); v=100*q[k,0].sum(1)/q[k,1].sum(1); return [round(100*z.mean(),1),*np.round(np.percentile(v,[2.5,97.5]),1)]
    l=ok&(out>=60); say('제안-특수 [완진전,10분내,1시간+]',[ci(det['제안'][k],det['특수대응단'][k],m) for k,m in (('hit',ok),('early',ok),('long',l))]); say('제안-기존',ci(det['제안']['hit'],det['기존']['hit'],ok))
    v={h:{n:(np.resize(RN[h][m][0],n),S10(pk(trn&(L.hq.values==h)),np.resize(RN[h][m][0],n))[0]) for n in range(m,m+9)} for h,m in alloc10(RN,21)[1].items()}; s21=alloc10(v,40,nmin={h:min(v[h]) for h in HQ})[0]; say('소방서 21곳 40대',pc(S10(p25,s21)))
    g=S10; F=lambda r,**k:(lambda x:[round(100*x[0]/p25['den'],1),round(100*x[1]/p25['den'],1)])(S10(p25,r,**k))
    say('범위별',{l_:F(new,lim=l_) for l_ in (-1,3,5,8,10,12,15,20,25,30,40,60,90,1e9)})
    q_={q:{k:F(PLN[k][0],q=q,**PLN[k][1]) for k in ('제안','제안≤10','제안≤20','특수대응단')} for q in (0,2,3,4,5,7,10,15,20)}; say('세팅별',q_)
    fl={n:alloc10(RN,n)[0] for n in range(20,91)}; cv={n:F(r) for n,r in fl.items()}; say('대수별',{n:cv[n] for n in (20,30,40,50,60,70,80,90)}); cv10={n:F(r,lim=10) for n,r in fl.items()}; cv20={n:F(r,lim=20) for n,r in fl.items()}
    e=lambda C,i,t:next((n for n in range(40,91) if C[n][i]>=t),None); say('세팅 5→3분과 같은 대수 [완진전, 10분내(≤10), 10분내(≤20)]',[e(cv,0,q_[3]['제안'][0]),e(cv10,1,q_[3]['제안≤10'][1]),e(cv20,1,q_[3]['제안≤20'][1])])
    ow={n:F(own_plan(n),lim=-1) for n in range(40,243,1)}; say('관할만으로 같은 대수',next((n for n in ow if ow[n][0]>=tb['제안'][4]),None)); say('관할만 곡선',{n:ow[n][0] for n in (40,60,80,100,120,140,160,200,242)}); 
    say('출발 지연',{d:F(new,lag=d)+F(new,lag=d,lim=10) for d in (0,2,3,4,5,6,8,10,15)}); say('주행 1.5배',[F(new,f=1.5),F(sp_,f=1.5)]); say('주행 1.2배',[F(new,f=1.2),F(sp_,f=1.2)])
    two,_=alloc10(RN,40,nmin={h:2 if h.startswith(('대구','강원','제주')) else 1 for h in HQ}); say('2대씩',F(two)); hb=lambda k:{h:round(100*k[ok&(hc==h)].mean(),1) for h in HQ}; d2=row(two,{})[0]; a_,b2,c_=hb(det['제안']['hit']),hb(det['특수대응단']['hit']),hb(d2['hit']); say('본부별[제안,특수,2대씩]',{h:[a_[h],b2[h],c_[h]] for h in HQ}); say('2대씩에서 특수보다 낮은 본부',[h for h in HQ if c_[h]<b2[h]])
    y=det['제안']['hit']; lagm=(det['제안']['A']-cr); say('소방대보다 늦음 중앙[보낸 평가화재, 도달]',[round(float(np.median(lagm[ok&(det['제안']['W']>0)&(lagm<1e8)])),1),round(float(np.median(lagm[y])),1)])
    yr={}
    for yy in range(2021,2026):
        m=L.yr.values!=yy; r_,_=alloc10(search10(m,9,seeds=(new,))); s_1,_=spec10(m); pp=pk(L.yr.values==yy); yr[yy]=[round(100*S10(pp,x)[0]/pp['den'],1) for x in (r_,s_1)]
    say('해마다 빼고 [제안,특수]',yr)
    PM={'제안':(new,{}),'특수':(sp_,{}),'제안≤10':(new,{'lim':10}),'제안≤20':(new,{'lim':20}),'기존':(mcl,{})}
    for nm,nz_ in (('위치·보정만',False),('주행 흔들림까지',True)):
        D_=mc(PM,B,noise=nz_); say(nm,{k:[np.round(v.mean(0),1).tolist(),np.round(np.percentile(v,[2.5,97.5],0),1).tolist()] for k,v in D_.items()}); d_=D_['제안']-D_['특수']; say(nm+' 차이',[np.round(d_.mean(0),1).tolist(),np.round(np.percentile(d_,[2.5,97.5],0),1).tolist()])
    o['_plans']={'new':new,'special':sp_,'mclp':mcl,'cmd':cmd,'two':two,'all':np.arange(nS)}; o['_curve']={'n':cv,'own':ow}; o['_fl']=fl; o['_det']=det
    return o
'''
open(V10+'all10.py','w').write(code_all); exec(code_all); O=allnum(40)

# ---- 94 ----
XY=pd.read_csv(V10+'dong_xy.csv').set_index('i')
def far():
    q=L[known].copy(); q['Tc']=T[offC+q.c.values,gg[known]]; q['Kc']=K[offC+q.c.values,gg[known]]; q['g']=gg[known]; a=q.groupby('g').agg(n=('w','size'),K=('Kc','median'),w=('w','median'),rs=('소방서거리',lambda s:num(s).median())); a['Ks']=[np.nanmedian(K[L.own.values[known&(gg==g)].clip(0),g]) for g in a.index] if len(a)<9999 else 0
    return a
a=far(); a['name']=U.sd.reindex(a.index)+' '+U.gk.reindex(a.index)+' '+U.dong.reindex(a.index); a['src']=XY.src.reindex(a.index)
b=a[(a.Ks>a.rs*2+15)|(a.K>45)].sort_values('Ks',ascending=False); print(len(a),len(b),int(b.n.sum())); print(b.head(45).round(1).to_string())

# ---- 95 ----
refresh(); XY=pd.read_csv(V10+'dong_xy.csv').set_index('i')
import warnings; warnings.filterwarnings('ignore')
def anomalies():
    a=far(); a['name']=U.sd.reindex(a.index)+' '+U.gk.reindex(a.index)+' '+U.dong.reindex(a.index); a['src']=XY.src.reindex(a.index)
    return a,a[((a.Ks>a.rs*2+10)&(a.rs>0)&(a.K>8))|(a.K>40)].sort_values('n',ascending=False)
a,b=anomalies(); print(len(a),len(b),int(b.n.sum())); print(b.round(1).to_string()); json.dump([int(i) for i in b.index],open(V10+'fix_list.json','w'))
r=XY.reindex(range(len(U))).lat.isna(); print('좌표 못 찾은 읍면동',int(r.sum()),'화재',int(U.n[r.values].sum()),U[r.values].sort_values('n',ascending=False).head(8)[['sd','gk','dong','n']].values.tolist())

# ---- 96 ----
fx=[int(i) for i in b.index if (b.Ks[i]>b.rs[i]*1.8+6 and b.rs[i]>0)]+[int(i) for i in np.where(r.values)[0]]; json.dump(fx,open(V10+'fix_list.json','w')); print(len(fx))
isl={'울릉군':None,'옹진군':['백령면','대청면','연평면','북도면','덕적면','자월면'],'제주시':['추자면','우도면'],'신안군':['비금면','도초면','흑산면','하의면','신의면','장산면'],'완도군':['노화읍','보길면','소안면','청산면','금일읍','금당면','생일면'],'진도군':['조도면'],'여수시':['남면','삼산면'],'통영시':['욕지면','사량면','한산면'],'강화군':['서도면']}
isle=np.array([r_.gk in isl and (isl[r_.gk] is None or r_.dong in isl[r_.gk]) for r_ in U.itertuples()]); print('섬 읍면',int(isle.sum()),'화재',int(U.n[isle].sum()),'2025 평가 화재',int((known&isle[gg]&okb&(L.yr.values==2025)).sum()),U[isle][['gk','dong']].values.tolist())

# ---- 97 ----
bx0=buildX if 'bx0' not in globals() else bx0
def buildX():
    X=bx0(); X[:,isle]=9e5; return X
refresh(); XY=pd.read_csv(V10+'dong_xy.csv').set_index('i')
a,b=anomalies(); b2=b[(b.Ks>b.rs*1.8+6)&(b.rs>0)&~isle[b.index]]; print('남은 이상',len(b2),int(b2.n.sum())); print(b2.round(1).to_string())
# 검증: 기록된 소방서 거리와 도로 거리(2025)
q=L[(L.yr.values==2025)&known&(L.own.values>=0)].copy(); g_=gg[q.index]; ks=K[q.own.values,g_]; r_=num(q['소방서거리']).values; m=(r_>0)&(r_<60)&np.isfinite(ks); tn=X_[q.own.values,g_]; old=np.hypot(NS['TT'][q.own.values,q.c.values],q.w.values); from scipy.stats import spearmanr; m&=(tn<9e4)
VAL={'거리 상관':round(float(np.corrcoef(r_[m],ks[m])[0,1]),3),'거리차 중앙 km':round(float(np.median(abs(r_[m]-ks[m]))),2),'순위상관 새':round(float(spearmanr(r_[m],tn[m])[0]),3),'순위상관 옛':round(float(spearmanr(r_[m],old[m])[0]),3),'n':int(m.sum())}
r=np.arange(len(u))%2; e=[]
for s in (0,1):
    P=fit(u[r==s]); t_=u[r!=s]; p=np.where(t_.m,g_time(t_.To,True,P),g_time(t_.To,False,P)); e.append((np.mean(p-t_.w),np.mean(abs(p-t_.w)),np.mean(abs(t_.To-t_.w)),np.mean(t_.To-t_.w)))
e=np.mean(e,0); VAL.update({'치우침':round(float(e[0]),2),'절대오차':round(float(e[1]),2),'보정 전 절대오차':round(float(e[2]),2),'보정 전 치우침':round(float(e[3]),2)}); print(VAL)
exec(code_all); O=allnum(300)

# ---- 110 ----
hqi={h:k for k,h in enumerate(HQ)}; eh=L.hq.map(hqi).values.astype(int); bh=np.array([hqi.get(h,-1) for h in src.hq.values])[:X_.shape[0]]
pr=pd.DataFrame({'g':gg,'h':eh,'y':L.yr.values}); cnt=pr.groupby('g').h.nunique(); two_g=cnt.index[cnt>1].tolist(); print('두 본부 읍면동',len(two_g),U.iloc[two_g][['sd','gk','dong']].values.tolist()[:20])
NG=X_.shape[1]; HB=len(HQ)
def _ext(X,rows):
    # 두 본부가 기록된 읍면동만 본부별 열을 덧붙인다: 열 = NG + k*HB + 본부
    E_=np.full((len(rows),len(two_g)*HB),9e5); 
    for k,g_ in enumerate(two_g):
        E_[np.arange(len(rows)),k*HB+bh[rows]]=X[:,g_]
    return np.hstack([X,E_])
_tw={g:k for k,g in enumerate(two_g)}; _is=np.zeros(NG,bool); _is[two_g]=True
def _gx(p):
    g=p['g'].copy(); m=np.where(_is[g])[0]
    if len(m): g[m]=[NG+_tw[int(x)]*HB+int(h) for x,h in zip(g[m],eh[p['i'][m]])]
    return np.ascontiguousarray(g.astype(np.int32))
if 'S10_old' not in globals(): S10_old,S10b_old=S10,S10b
def S10(p,rows,q=5,lag=0,lim=1e9,rest=120,full=False,f=1.,z=None):
    rows=np.asarray(rows); X=db(_ext(np.where(X_[rows]>=9e5,9e5,X_[rows]*f),rows)); b=i4(rows); st=np.zeros(3,np.int32); A=E=W=None
    if full: A,E,W=np.zeros(p['n']),np.zeros(p['n']),np.zeros(p['n'],np.int32)
    if 'gx' not in p: p['gx']=_gx(p)
    P_=lambda a:ptr(a) if full else None; ov=p['ov'] if f==1 else db(np.where(p['ov']>=0,p['ov']*f,-1)); zz=p['z'] if z is None else db(z)
    h=SL(p['n'],ptr(p['t']),ptr(p['gx']),ptr(p['mu']),ptr(ov),ptr(zz),ptr(p['own']),ptr(p['dp']),ptr(p['cr']),ptr(p['e']),ptr(p['ok']),len(rows),ptr(b),X.shape[1],ptr(X),ctypes.c_double(q),ctypes.c_double(lag),ctypes.c_double(lim),ctypes.c_double(rest),P_(A),P_(E),P_(W),ptr(st))
    return (h,st,A,E,W) if full else (h,st[2],st[0],st[1])
def S10b(p,rows,Xm,z,ov=None,q=5,lag=0,lim=1e9,rest=120,full=False,noise=True):
    rows=np.asarray(rows); X=db(_ext(Xm[rows],rows)); b=i4(rows); st=np.zeros(3,np.int32); A=E=W=None; sx,sy=db(SG[0]),db(SG[1])
    if 'gx' not in p: p['gx']=_gx(p)
    if full: A,E,W=np.zeros(p['n']),np.zeros(p['n']),np.zeros(p['n'],np.int32)
    P_=lambda a:ptr(a) if full else None; ov=p['ov'] if ov is None else db(ov); zz=db(z)
    h=SB(p['n'],ptr(p['t']),ptr(p['gx']),ptr(p['mu']),ptr(ov),ptr(zz),ptr(p['own']),ptr(p['dp']),ptr(p['cr']),ptr(p['e']),ptr(p['ok']),len(rows),ptr(b),X.shape[1],ptr(X),ctypes.c_double(q),ctypes.c_double(lag),ctypes.c_double(lim),ctypes.c_double(rest),len(sx) if noise else 0,ptr(sx),ptr(sy),P_(A),P_(E),P_(W),ptr(st))
    return (h,st,A,E,W) if full else (h,st[2],st[0],st[1])
print('본부 표지',np.unique(bh)[:3],'g dtype',p25['g'].dtype)
h1=S10(p25,O['_plans']['new'],full=True); print(h1[0],h1[1],'브라우저와 다른 배정',int((h1[4]!=w).sum()))
O1=O; exec(code_all); O=allnum(300)

O=allnum(300)
