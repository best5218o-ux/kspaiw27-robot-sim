"""시뮬레이터 데이터 만들기 — 읍면동 수요점 2,138 × 거점 261(소방서 242 + 특수대응단 19) 주행시간(분, uint8) 등"""
import re,json,base64
from core import *
E2=E; types=['붕괴','누출','폭발','위험물화재','테러']
cnt=np.zeros((P,5),int)
for t,c in A.qn.groupby(['pt','유형']).size().items(): cnt[int(t[0]),types.index(t[1])]=c
assert cnt.sum()==len(A.qn)
fu=np.zeros(P); fu[P_r:]=A.fu[A.fu_idx]
# 지하층 화재 배분은 run_ext 와 같은 규칙
ug={}
for t in open('ug_fire_sgg.txt',encoding='utf-8').read().replace('\n','').split(';'):
    k,v=t.rsplit(' ',1); ug[k]=int(v)
sk=lambda s:{'강원특별자치도':'강원','전북특별자치도':'전북','제주특별자치도':'제주','세종특별자치시':'세종','경기도':'경기','경상남도':'경상남','경상북도':'경상북','충청남도':'충청남','충청북도':'충청북','전라남도':'전라남'}.get(s,s.replace('광역시','').replace('특별시',''))
kk=np.array([sk(s)+str(g).replace(' ','') if str(g)!='nan' else sk(s)+sk(s) for s,g in zip(E['sido'],E['gu'])]); nE=E['n'].values.astype(float); dU=np.zeros(P)
for k,v in ug.items():
    m=np.where(kk==k)[0]
    if len(m)==0: m=np.where([z.startswith(k) or k.startswith(z) for z in kk])[0]
    if len(m): dU[m]+=v/5*nE[m]/nE[m].sum()
X=pd.read_csv('special_units.csv'); TS=np.nan_to_num(np.load('tt_special_min.npy'),nan=999)
Tall=np.vstack([TP,TS]); q=np.clip(np.ceil(np.round(Tall*60,6)),0,65535).astype('<u2'); b=q/60   # 1초 단위 올림
# 30분 경계가 반올림으로 바뀌지 않게 확인
assert ((q<=1800)==(Tall<=30+1e-6)).all() and ((q<=1200)==(Tall<=20+1e-6)).all()
HQs=list(HQ); Z=np.load('robot_plans.npz'); xs=Z['A']
prov=json.loads(re.search(r'"prov":(\[.*?\])\s*[,}]\s*(?:"|$)',open('../../앱/data.js',encoding='utf-8').read(),re.S).group(1)) if False else None
src=open('../../앱/data.js',encoding='utf-8').read(); old=json.loads(src[src.index('{'):src.rindex('}')+1]); prov=old['prov']
short=lambda h:re.sub('소방재난본부|소방안전본부|재난안전본부|통합특별시소방본부|소방본부','',h).replace('경상','경북')
_t=((pd.to_datetime(A.qn['신고년월일']+' '+A.qn['신고시각'])-pd.Timestamp('2025-01-01')).dt.total_seconds()/60).astype(int)
_o=np.argsort(_t.values,kind='stable'); _tt=_t.values[_o]; ev=[np.diff(np.concatenate([[0],_tt])).tolist(),A.qn['pt'].astype(int).values[_o].tolist()]
from mex import Q100
QT=Q100.tolist()
D={'hq':[short(h) for h in HQs],
 'st':[[HQs.index(h),n.replace('소방서',''),round(float(la),4),round(float(lo),4)] for h,n,la,lo in zip(S['본부'],S['소방서'],S['lat'],S['lon'])]+[[HQs.index(h),o,round(la,4),round(lo,4),1] for h,o,la,lo in zip(X['본부'],X['조직'],X['lat'],X['lon'])],
 'pt':[[HQs.index(home[i]),round(float(la),4),round(float(lo),4),*map(int,cnt[i]),round(float(fu[i]),2),round(float(dU[i]),3),nm] for i,(la,lo,nm) in enumerate(zip(np.concatenate([E.lat.values,U.lat.values[A.fu_idx]]),np.concatenate([E.lon.values,U.lon.values[A.fu_idx]]),[f"{g if str(g)!='nan' else s} {e if str(e)!='nan' else ''}".strip() for s,g,e in zip(E['sido'],E['gu'],E['emd'])]+[f"{U['sgg'][i]}(지하·역사)" for i in A.fu_idx]))],
 'plans':{**{k:Z[k].tolist() for k in ('B','S','R','P','H','D')}},'special':[int(v) for v in xs],
 'prov':prov,'ev':ev,'Q':QT,'T':base64.b64encode(q.tobytes()).decode(),'gap':[round(float(v),1) for v in json.load(open('robot_curve.json'))['gap']['2025'][:61]],'ver':'2026-12-25 v10'}
D['hq']=['경기남부' if h=='경기' else h for h in D['hq']]
open('../../앱v6/data.js','w',encoding='utf-8').write('window.D='+json.dumps(D,ensure_ascii=False,separators=(',',':')))
print(len(D['st']),len(D['pt']),q.shape,sum(D['special']),D['hq'])
