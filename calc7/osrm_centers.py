"""119안전센터(화재 위치) × 소방서 242곳·특수대응단 21곳 도로 주행시간(분). OSRM 공개 서버, 도로 자유주행"""
import numpy as np,pandas as pd,json,subprocess,time
C=pd.read_csv('centers.csv'); S=pd.read_csv('../v6/stations.csv'); A=pd.read_csv('../v6/special_units.csv')
src=np.vstack([d[['lat','lon']].astype(float).values for d in (S,A)]); D=np.full((len(src),len(C)),np.nan)
for a in range(0,len(src),50):
    s=src[a:a+50]
    for b in range(0,len(C),50):
        k=np.arange(b,min(b+50,len(C))); c=';'.join('%.6f,%.6f'%(x[1],x[0]) for x in s)+';'+';'.join('%.6f,%.6f'%(C.lon[i],C.lat[i]) for i in k)
        u='https://router.project-osrm.org/table/v1/driving/%s?sources=%s&destinations=%s&annotations=duration'%(c,';'.join(map(str,range(len(s)))),';'.join(str(len(s)+i) for i in range(len(k))))
        for t in range(6):
            o=subprocess.run(['curl','-s','-m','90','-A','kspaiw27-robot-sim/1.0',u],capture_output=True,text=True).stdout
            try: j=json.loads(o)
            except Exception: j={}
            if 'durations' in j: break
            time.sleep(4)
        else: raise SystemExit('fail '+o[:200])
        D[np.ix_(range(a,a+len(s)),k)]=np.array([[np.nan if v is None else v for v in r] for r in j['durations']],float)/60; time.sleep(.6)
    print(a,flush=True)
np.save('tt_centers.npy',D); print('done',D.shape,np.isnan(D).sum())
