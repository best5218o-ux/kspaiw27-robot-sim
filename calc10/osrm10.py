"""출발지(소방서·특수대응단·안전센터) × 같은 본부 읍면동: OSRM 도로 주행시간(분)·거리(km). 받은 쌍은 건너뛴다. 좌표가 생긴 읍면동만."""
import numpy as np,pandas as pd,json,subprocess,time,os
s=pd.read_csv('src.csv'); g=pd.read_csv('dong_hq.csv'); d=pd.read_csv('dong_xy.csv').set_index('i'); f='od.npz'
T=np.full((len(s),len(pd.read_csv('dong.csv'))),np.nan,np.float32); K=T.copy()
if os.path.exists(f): z=np.load(f); T,K=z['T'],z['K']
n=0
for h in s.hq.unique():
    a=np.where(s.hq==h)[0]; b=np.array([i for i in g.g[g.hq==h].unique() if i in d.index and not np.isnan(d.lat[i])]); b=b[np.isnan(T[np.ix_(a,b)]).any(0)] if len(b) else b
    for i0 in range(0,len(a),50):
        for j0 in range(0,len(b),50):
            A=a[i0:i0+50]; D=b[j0:j0+50]
            c=';'.join('%.5f,%.5f'%(s.lon[i],s.lat[i]) for i in A)+';'+';'.join('%.5f,%.5f'%(d.lon[i],d.lat[i]) for i in D)
            u='https://router.project-osrm.org/table/v1/driving/%s?sources=%s&destinations=%s&annotations=duration,distance'%(c,';'.join(map(str,range(len(A)))),';'.join(str(len(A)+k) for k in range(len(D))))
            for t in range(6):
                o=subprocess.run(['curl','-s','-m','90','-A','kspaiw27-robot-sim/1.0',u],capture_output=True,text=True).stdout
                try: j=json.loads(o)
                except Exception: j={}
                if j.get('code')=='Ok': break
                time.sleep(5*(t+1))
            else: print('fail',h,i0,j0,o[:100],flush=True); continue
            q=lambda m:np.array([[np.nan if v is None else v for v in r] for r in m],np.float32)
            T[np.ix_(A,D)]=q(j['durations'])/60; K[np.ix_(A,D)]=q(j['distances'])/1000; n+=1; time.sleep(.8)
    np.savez(f,T=T,K=K); print(h,len(a),len(b),n,flush=True)
print('done')
