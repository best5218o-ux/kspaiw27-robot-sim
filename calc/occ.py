"""지하층에서 시작된 건축물 화재(2021~2025, 소방청 화재정보 15155635 세 파일)의 출동~귀소 시간. 로봇이 한 번 나가면 묶이는 시간의 대용.
현장 활동 = (출동~귀소) − 2×(출동~도착): 돌아오는 시간이 갈 때와 같다고 본다."""
import pandas as pd,numpy as np,json
c=['발화층','출동일시','도착일시','귀소일시']; X=pd.concat([pd.read_pickle('../raw_v6/'+f)[c] for f in ('f2123.pkl','f2024.pkl','fire25.pkl')]); fl=pd.to_numeric(X['발화층'],errors='coerce'); u=X[fl<0]; T={k:pd.to_datetime(u[k],errors='coerce') for k in c[1:]}
m=lambda a,b:(T[b]-T[a]).dt.total_seconds()/60
occ=m('출동일시','귀소일시'); on=occ-2*m('출동일시','도착일시'); ok=(occ>0)&(occ<=2880); O={'화재 전체':len(X),'지하층':len(u),'시각이 맞는 건':int(ok.sum()),'평균':round(occ[ok].mean(),1),'중앙':float(occ[ok].median()),'현장 60분 초과 %':round(100*(on[ok]>60).mean(),1),'현장 48분 초과 %':round(100*(on[ok]>48).mean(),1),'q100':np.percentile(occ[ok],np.arange(.5,100,1)).round(1).tolist()}
json.dump(O,open('occ.json','w'),ensure_ascii=False); print({k:v for k,v in O.items() if k!='q100'},np.mean(O['q100']))
