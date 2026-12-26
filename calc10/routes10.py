"""로봇이 실제로 달리는 (거점, 읍면동) 쌍의 도로 모양: OSRM. 한 요청에 한 거점의 읍면동 8곳을 왕복으로 묶고 경유점에서 자른다."""
import pandas as pd,json,subprocess,time,os,sys
s=pd.read_csv('src.csv'); d=pd.read_csv('dong_xy.csv').set_index('i'); P=json.load(open('pairs.json')); f='routes.json'; R=json.load(open(f)) if os.path.exists(f) else {}
def enc(p):
    o='';px=py=0
    def e(v):
        v=~(v<<1) if v<0 else v<<1; r=''
        while v>=32: r+=chr((32|(v&31))+63); v>>=5
        return r+chr(v+63)
    for x,y in p:
        X,Y=round(x*1e4),round(y*1e4); o+=e(Y-py)+e(X-px); px,py=X,Y
    return o
def simp(p,t=.0006):
    if len(p)<3: return p
    k=[0,len(p)-1]; st=[(0,len(p)-1)]
    while st:
        a,b=st.pop(); ax,ay=p[a]; bx,by=p[b]; dx,dy=(bx-ax)*.8,by-ay; L=(dx*dx+dy*dy)**.5 or 1e-12; m=0;j=-1
        for i in range(a+1,b):
            q=abs((p[i][0]-ax)*.8*dy-(p[i][1]-ay)*dx)/L if L>1e-9 else ((p[i][0]-ax)**2+(p[i][1]-ay)**2)**.5
            if q>m: m,j=q,i
        if m>t: k.append(j); st+=[(a,j),(j,b)]
    return [p[i] for i in sorted(k)]
by={}
for b,g in P:
    if f'{b}_{g}' not in R and g in d.index: by.setdefault(b,[]).append(g)
n=0;tot=sum(map(len,by.values()));print('남은 쌍',tot,flush=True)
for b,gs in by.items():
    for k in range(0,len(gs),8):
        G=gs[k:k+8]; B='%.5f,%.5f'%(s.lon[b],s.lat[b]); c=';'.join(B+';%.5f,%.5f'%(d.lon[g],d.lat[g]) for g in G)
        u=f'https://router.project-osrm.org/route/v1/driving/{c}?overview=full&geometries=geojson&continue_straight=false&annotations=false'
        for t in range(5):
            o=subprocess.run(['curl','-s','-m','90','-A','kspaiw27-robot-sim/1.0',u],capture_output=True,text=True).stdout
            try: j=json.loads(o)
            except Exception: j={}
            if j.get('code')=='Ok': break
            time.sleep(4*(t+1))
        else: print('fail',b,k,o[:80],flush=True); continue
        g0=j['routes'][0]['geometry']['coordinates']; w=[x['location'] for x in j['waypoints']]; i=0; cut=[]
        for a in w:
            r=next((q for q in range(i,len(g0)) if abs(g0[q][0]-a[0])<2e-5 and abs(g0[q][1]-a[1])<2e-5),None)
            if r is None: cut=None; break
            cut.append(r); i=r
        if cut:
            for q,g in enumerate(G): R[f'{b}_{g}']=enc(simp(g0[cut[2*q]:cut[2*q+1]+1]))
        else: print('cut fail',b,k,flush=True)
        n+=len(G); time.sleep(.8)
    json.dump(R,open(f,'w')); 
    if n%200<8: print(n,'/',tot,len(R),flush=True)
print('done',len(R))
