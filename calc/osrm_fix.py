import numpy as np,pandas as pd,json,subprocess,time
E=pd.read_csv('emd_points.csv'); ch=np.load('changed.npy'); S=pd.read_csv('stations.csv'); A=pd.read_csv('special_units.csv'); N=pd.read_csv('national_units.csv')
src=np.vstack([d[['lat','lon']].values for d in (S,A,N)]); D=np.full((len(src),len(ch)),np.nan); K=D.copy()
for a in range(0,len(src),45):
    s=src[a:a+45]; c=';'.join('%.6f,%.6f'%(x[1],x[0]) for x in s)+';'+';'.join('%.6f,%.6f'%(E.lon[k],E.lat[k]) for k in ch)
    u='https://router.project-osrm.org/table/v1/driving/%s?sources=%s&destinations=%s&annotations=duration,distance'%(c,';'.join(map(str,range(len(s)))),';'.join(str(len(s)+k) for k in range(len(ch))))
    for t in range(5):
        o=subprocess.run(['curl','-s','-m','90',u],capture_output=True,text=True).stdout
        try: j=json.loads(o)
        except Exception: j={}
        if 'durations' in j: break
        time.sleep(4)
    else: raise SystemExit('fail '+o[:200])
    f=lambda M:np.array([[np.nan if v is None else v for v in r] for r in M],float)
    D[a:a+len(s)]=f(j['durations'])/60; K[a:a+len(s)]=f(j['distances'])/1000; time.sleep(.8)
n=len(S); m=len(A)
for fn,lo,hi,M in (('tt_emd_min.npy',0,n,D),('tt_emd_km.npy',0,n,K),('tt_special_min.npy',n,n+m,D),('tt_national_min.npy',n+m,len(src),D)):
    T=np.load(fn); old=T[:,ch].copy(); T[:,ch]=M[lo:hi]; np.save(fn,T); print(fn,np.isnan(M[lo:hi]).sum(),'바뀐 평균 분',np.nanmean(np.abs(old-M[lo:hi])).round(1))
i=list(ch).index(382); print('안산 성곡동',[(S['소방서'][j],round(D[j,i],1)) for j in np.argsort(D[:n,i])[:3]])
