"""시뮬레이터 자료: 인수 = 자료 폴더"""
import sys,os,json; D=os.path.abspath(sys.argv[1]); H=os.path.dirname(os.path.abspath(__file__)); HERE=H; os.chdir(D); sys.path.insert(0,D)
from model7 import *
PL=np.load('plans9.npz'); O9=json.load(open('out9.json')); PO=np.load('plans9b.npz')['관할']; PB=np.load('plans9e.npz')['많은순']; CB=json.load(open('out9b.json'))['기존기준'][2:]; sh=lambda h:{'서울소방재난본부':'서울','경기재난안전본부':'경기남부','경기북부소방재난본부':'경기북부','경상소방본부':'경북'}.get(h,h[:4] if h.startswith('전남광주') else h[:2])
hs_=[sh(h) for h in HQ]; hi={h:i for i,h in enumerate(HQ)}; ch=[hi[h] for h in C.hq]; allT=TT; ahq=[hi[h] for h in list(S['본부'])+list(SP['본부'])]; mem=[[j for j in range(len(allT)) if ahq[j]==h] for h in range(len(HQ))]
P=[]
for f in json.load(open('prov.json'))['features']:
    g=f['geometry']
    for q in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']): P.append([[round(x,3),round(y,3)] for x,y in q[0]])
nm=[re.sub('소방서$','',s) for s in S['소방서']]+[str(r[1]) for r in SP.itertuples(index=False)]
d={'hq':hs_,'n':nm,'sla':[round(float(v),4) for v in list(S.lat)+list(SP.lat)],'slo':[round(float(v),4) for v in list(S.lon)+list(SP.lon)],'shq':ahq,'ns':ns,'cn':[str(v) for v in C.cen],'cla':[round(v,4) for v in C.lat],'clo':[round(v,4) for v in C.lon],'chq':ch,'mem':mem,'T':[[int(round(min(allT[j,c],999)*1000)) for j in mem[ch[c]]] for c in range(len(C))],'plan':{'new':PL['새'].tolist(),'busy':PB.tolist(),'mclp':PL['기존'].tolist(),'special':sorted(int(v) for v in PL['특수40']),'cmd':PO.tolist(),'two':np.load('plans9l.npz')['둘'].tolist()},'mc':CB,'poly':P}
import pickle; D=pickle.load(open('events25.pkl','rb')).sort_values('t'); t0=D.t.min()
d['g']=[D.c.tolist(),D.w.astype(int).tolist(),D.dep.astype(int).tolist(),D.out.clip(0,2880).astype(int).tolist(),D.ok.astype(int).tolist(),((D.t-t0).dt.total_seconds()/60).astype(int).tolist(),D.crew.clip(-99,2880).astype(int).tolist()]
d['fleet']=O9['fleet']
own=[]
for i in range(len(C)):
    J=np.where((S['본부'].values==C.hq.values[i])&(S['소방서'].values==C.st.values[i]))[0]
    if len(J)==0: J=np.where(S['본부'].values==C.hq.values[i])[0]; J=J[[TT[J,i].argmin()]]
    own.append(int(J[0]))
d['own']=own
open(HERE+'/data.js','w').write('window.D='+json.dumps(d,ensure_ascii=False,separators=(',',':'))); print(os.path.getsize(HERE+'/data.js'),hs_,nm[-3:])
