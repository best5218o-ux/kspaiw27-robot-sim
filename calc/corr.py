"""실제/계산 주행시간 비율. 소방청 화재현황 2024의 출동→도착 시간을, 소방서·안전센터·지역대 가운데 현장에 가장 가까운 기관의 거리에 맞춘다(선착대 기준).
v14까지는 안전센터 거리만 써서 더 가까운 지역대가 먼저 도착한 기록이 섞였다."""
import numpy as np,pandas as pd,json
def table(b=(2,3,4,5,6,7,8,10,12,15,20,25,40),mode='near'):
    D=pd.read_pickle('../raw_v6/f2024.pkl'); T=np.load('tt_emd_min.npy'); K=np.load('tt_emd_km.npy') if False else np.load('../tt_emd_km.npy'); T0=np.load('../tt_emd_min.npy'); ok=~np.isnan(T0)&~np.isnan(K)
    v=D[(D.mv>0)&(D.mv<=90)&(D.kc>0)].copy(); v['km']=np.minimum(np.where(v.kz>0,v.kz,999),np.minimum(v.kc,np.where(v.ks>0,v.ks,999)))
    if mode=='solo': v=v[(v.kz.fillna(0)==0)&(v.kc<=v.ks)]; v['km']=v.kc
    if mode=='old': v['km']=v.kc
    R=[]
    for lo,hi in zip(b,b[1:]):
        q=v[(v.km>=lo)&(v.km<hi)]; d=q.km.mean(); m=ok&(np.abs(K-d)<.05*d); t=T0[m].mean(); s=q.mv.std()/np.sqrt(len(q)); R.append((lo,hi,len(q),d,q.mv.mean(),s,t,q.mv.mean()/t))
    return pd.DataFrame(R,columns=['lo','hi','n','km','실제','se','계산','비율'])
if __name__=='__main__':
    for m in ('near','solo','old'): print(m); print(table(mode=m).round(2).to_string(index=False))
    t=table(); json.dump({'x':t['계산'].round(2).tolist(),'y':t['비율'].round(3).tolist(),'n':t.n.tolist(),'lo':t.lo.tolist(),'hi':t.hi.tolist()},open('speed.json','w'))
