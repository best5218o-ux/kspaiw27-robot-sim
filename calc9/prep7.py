"""화재 자료 → fires.pkl, 119안전센터 → centers.csv"""
import pandas as pd,numpy as np,re
def rd(p):
    for e in ('utf-8-sig','cp949'):
        try: return pd.read_csv(p,encoding=e,dtype=str,low_memory=False)
        except UnicodeDecodeError: pass
f=rd('../raw_v6/15163122.csv')
for c in ['접수일시','출동일시','도착일시','완진일시']: f[c]=pd.to_datetime(f[c].str[:16],format='%Y-%m-%d %H:%M',errors='coerce')
t=lambda a:(f[a]-f['접수일시']).dt.total_seconds()/60
f['dep'],f['crew'],f['out']=t('출동일시'),t('도착일시'),t('완진일시'); f['w']=f.crew-f.dep; f['yr']=f['접수일시'].dt.year; f['fl']=pd.to_numeric(f['발화층'],errors='coerce'); f['t']=f['접수일시']
n={'전체':len(f)}; b=f[f['화재유형']=='건축,구조물'].copy(); n['건축물']=len(b)
b=b[b['진압결과']!='자체진화']; n['자체진화 제외']=len(b)
b=b[b.out>b.crew]; n['도착 때 안 꺼짐']=len(b)
b=b[(b.dep>=0)&(b.w>=0)&(b.w<=60)&(b.dep<=30)&(b.out<=2880)]; n['시각 이상 제외']=len(b)
# 센터 좌표
S=pd.read_csv('../v6/stations.csv'); G=pd.read_csv('centers_geo.csv',dtype=str); HQ=list(dict.fromkeys(S['본부']))
nm=lambda s:re.sub(r'\s|119|안전센터|소방서','',str(s))
def hq(s):
    s=str(s)
    if '경기' in s: return ('경기북부소방재난본부','경기재난안전본부')
    if '경남' in s or '경상남' in s: return ('경남소방본부','창원소방본부')
    if '창원' in s: return ('창원소방본부','경남소방본부')
    M={'서울':'서울','부산':'부산','대구':'대구','인천':'인천','전남':'전남','광주':'전남','전라남':'전남','대전':'대전','울산':'울산','세종':'세종','강원':'강원','충북':'충북','충청북':'충북','충남':'충남','충청남':'충남','전북':'전북','전라북':'전북','경북':'경상','경상북':'경상','제주':'제주'}
    for k in sorted(M,key=len,reverse=True):
        if k in s: return tuple(h for h in HQ if h.startswith(M[k]))
    raise ValueError(s)
st={}; 
for i,r in S.iterrows(): st.setdefault(nm(r['소방서']),[]).append(i)
cen={}
for i,r in G.iterrows():
    if pd.isna(r.lat): continue
    cen.setdefault(nm(r['119안전센터명']),[]).append((r['시도본부'],nm(r['소방서명']),float(r.lat),float(r.lon),r.how))
km=lambda a,b,c,d:111.2*np.hypot(a-c,(b-d)*np.cos(np.radians(36.3)))
rows=[]; key={}
for k,g in b.groupby(['시도본부','소방서','119안전센터'],dropna=False):
    H=hq(k[0]); js=[i for i in st.get(nm(k[1]),[]) if S['본부'][i] in H]; j=js[0] if js else None
    cand=[x for x in cen.get(nm(k[2]),[]) if set(hq(x[0]))&set(H)]; same=[x for x in cand if x[1]==nm(k[1])]; use=same or cand
    la=lo=None; how='없음'
    if use:
        x=use[0] if j is None else min(use,key=lambda x:km(x[2],x[3],float(S.lat[j]),float(S.lon[j])))
        if j is None or km(x[2],x[3],float(S.lat[j]),float(S.lon[j]))<60: la,lo,how=x[2],x[3],'센터('+x[4]+')'
    if la is None and j is not None: la,lo,how=float(S.lat[j]),float(S.lon[j]),'소방서'
    if la is None: key[k]=-1; continue
    key[k]=len(rows); rows.append((*k,S['본부'][j] if j is not None else H[0],la,lo,how,len(g)))
C=pd.DataFrame(rows,columns=['hq0','st','cen','hq','lat','lon','how','n']); C.to_csv('centers.csv',index=False)
b['c']=[key[k] for k in zip(b['시도본부'],b['소방서'],b['119안전센터'])]
n['위치 없음']=int((b.c<0).sum()); b=b[b.c>=0]; n['분석']=len(b)
b=b.rename(columns={'장소':'place'})[['yr','t','dep','crew','out','w','fl','place','c']].reset_index(drop=True); b.to_pickle('fires.pkl')
print(n); print(C.groupby('how').n.sum()/C.n.sum()); print(b.groupby('yr').size().to_dict()); print('소방서 못 찾은 센터',int((C.hq.isna()).sum()))
