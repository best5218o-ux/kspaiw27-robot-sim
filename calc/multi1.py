"""2023·2024 투입 후보 사건 만들기(2025와 같은 큰 분류). 좁은 정의는 하위 항목 이름이 해마다 달라 뜻이 같은 것끼리 맞춘다."""
import pandas as pd,re,json,numpy as np
from geo import norm_unit
A=pd.read_pickle('../raw_v6/all_rescue.pkl'); A=A[A.yr.isin(['2023','2024','2025'])].copy(); s=A['사고원인코드명_사고종별'].fillna('')
mp={'붕괴·도괴(깔림)':'붕괴','누출사고':'누출','테러(의심)':'테러','폭발':'폭발'}; A['유형']=A['사고원인'].map(mp); A.loc[(A['사고원인']=='화재')&s.str.contains('위험물·가스제조소'),'유형']='위험물화재'
B=A[A['유형'].notna()].copy(); s=B['사고원인코드명_사고종별'].fillna(''); t=B['유형']
drop=((t=='붕괴')&(s.isin(['기타','기타 붕괴·도괴','가로등','가로수','적재물','강풍','지진','태풍','폭설','기타 강풍','기타 지진','기타 태풍','기타 폭설'])))|((t=='누출')&s.isin(['기타','기타 누출','기타 방사능','군사용']))|((t=='테러')&s.isin(['감금·인질','기타 테러(의심)','방사능']))
B['narrow']=~drop
sido=lambda x:{'강원도':'강원특별자치도','전라북도':'전북특별자치도'}.get(x,x)
B['발생장소_시']=B['발생장소_시'].map(sido); K=['발생장소_시','발생장소_구','발생장소_동','신고년월일','신고시각']
out=[]
for y,g in B.groupby('yr'):
    w=g.drop_duplicates(K); n=g[g.narrow].drop_duplicates(K); print(y,'행',len(g),'사건(넓은)',len(w),'좁은 행',int(g.narrow.sum()),'사건(좁은)',len(n),n['유형'].value_counts().to_dict())
    w=w.assign(d='wide'); n=n.assign(d='narrow'); out+=[w,n]
Q=pd.concat(out); Q['unit']=[norm_unit(a,b) for a,b in zip(Q['발생장소_시'],Q['발생장소_구'])]; Q['emd']=Q['발생장소_동'].fillna('').astype(str).str.strip(); Q['gu']=Q['발생장소_구'].fillna('').astype(str)
print(sorted(Q['발생장소_시'].fillna('?').unique())); Q[K+['yr','d','유형','사고원인코드명_사고종별','unit','emd','gu']].to_pickle('Qmulti.pkl'); pd.read_pickle('Qmulti.pkl').drop(columns='사고원인코드명_사고종별').to_csv('events_2023_2025.csv.gz',index=False,compression={'method':'gzip','mtime':0})
E_=pd.read_csv('emd_points.csv'); have=set(E_['unit']+'|'+E_['emd'].fillna('').astype(str)); k=Q['unit']+'|'+Q['emd']; new=Q[~k.isin(have)]; print('지점',k.nunique(),'새 지점',new.groupby(['unit','emd']).ngroups,'새 지점 사건 비율',{(y,d):round(float((~k[(Q.yr==y)&(Q.d==d)].isin(have)).mean()),3) for y in ('2023','2024','2025') for d in ('narrow','wide')})
