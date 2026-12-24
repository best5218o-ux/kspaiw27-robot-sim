# robot.py 에서 exec: 평가용 사건 묶음 ED(제외한 사건, 건축물 화재, 지하층 화재 등)
q=A.qn; raw=pd.read_csv('raw/15062386.csv',encoding='cp949',dtype=str); K_=['발생장소_시','발생장소_구','발생장소_동','신고년월일','신고시각']; raw['id']=raw.groupby(K_,dropna=False).ngroup()
from geo import norm_unit
def ev_of(R):
    R=R.drop_duplicates('id').copy(); R['unit']=[norm_unit(a,b) for a,b in zip(R['발생장소_시'],R['발생장소_구'])]; R['emd']=R['발생장소_동'].fillna('').astype(str).str.strip(); R['pt']=(R['unit'].astype(str)+'|'+R['emd']).map(A.pid); return R
def dv_(R): d=np.zeros(P); c=R[R.pt.notna()].groupby('pt').size(); d[c.index.astype(int)]=c.values; return d
qr=pd.read_csv('q_rescue_2025.csv',dtype=str); fam=raw[raw['접수번호'].isin(qr['접수번호'])]; keep=raw.merge(q[K_].drop_duplicates(),on=K_)['id'].unique()
nt=q.merge(raw.groupby(K_,dropna=False).size().rename('nt').reset_index(),on=K_,how='left')['nt'].values
N_KEEP=int(A.V.n_rows)
ED={'제외한 사건':dv_(ev_of(fam[~fam['id'].isin(keep)])),'건축물 화재':dv_(ev_of(raw[(raw['사고원인']=='화재')&(raw['사고원인코드명_사고종별']=='건축·구조물')])),'지하층 화재':np.load('dU.npy'),'출동대 3곳 이상':A.dvec(q[nt>=3])}
O['사건 수']={'다섯 종류 행':len(fam),'분류로 뺀 행':len(fam)-N_KEEP,'그 가운데 남긴 사건과 장소·신고시각이 겹치지 않는 행':int((~fam['id'].isin(keep)).sum()),'사건':len(q),'출동대 1곳(%)':r1(100*(nt==1).mean()),'출동대 3곳 이상(%)':r1(100*(nt>=3).mean())}; print(O['사건 수'])
