"""새 읍면동 지점(2023·2024) × 소방서 242곳·특수대응단 21곳 도로 주행시간"""
import numpy as np,pandas as pd,json,subprocess,time,os
while not os.path.exists('emd_new.csv'): time.sleep(5)
time.sleep(2); E=pd.read_csv('emd_new.csv'); S=pd.read_csv('stations.csv'); A=pd.read_csv('special_units.csv'); src=np.vstack([d[['lat','lon']].values for d in (S,A)]); ok=np.where(E.lat.notna())[0]; D=np.full((len(src),len(E)),np.nan)
for a in range(0,len(src),50):
    s=src[a:a+50]
    for b in range(0,len(ok),50):
        k=ok[b:b+50]; c=';'.join('%.6f,%.6f'%(x[1],x[0]) for x in s)+';'+';'.join('%.6f,%.6f'%(E.lon[i],E.lat[i]) for i in k)
        u='https://router.project-osrm.org/table/v1/driving/%s?sources=%s&destinations=%s&annotations=duration'%(c,';'.join(map(str,range(len(s)))),';'.join(str(len(s)+i) for i in range(len(k))))
        for t in range(6):
            o=subprocess.run(['curl','-s','-m','90','-A','kspaiw27-robot-sim/1.0',u],capture_output=True,text=True).stdout
            try: j=json.loads(o)
            except Exception: j={}
            if 'durations' in j: break
            time.sleep(4)
        else: raise SystemExit('fail '+o[:200])
        D[np.ix_(range(a,a+len(s)),k)]=np.array([[np.nan if v is None else v for v in r] for r in j['durations']],float)/60; time.sleep(.5)
    print(a,flush=True); np.save('tt_new_min.npy',D)
print('done',D.shape,np.isnan(D).sum())
