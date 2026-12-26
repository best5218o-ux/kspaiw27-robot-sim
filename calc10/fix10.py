"""행정동 중심점이 산속이라 먼 도로에 붙은 곳을 이름 검색 좌표로 바꾼다. 인수: 번호 목록 파일. 결과 dong_fix.json {번호:[위도,경도]}"""
import json,os,re,pandas as pd,numpy as np,pickle,subprocess,time,urllib.parse
U=pd.read_csv('dong.csv').set_index('i'); A=pickle.load(open('sgg.pkl','rb')); f='dong_fix.json'; F=json.load(open(f)) if os.path.exists(f) else {}
sp=lambda g:re.sub(r'^(\S+시)(\S+구)$',r'\1 \2',g); km=lambda a,b,p,q:111.2*np.hypot(a-p,(b-q)*.805)
for i in json.load(open('fix_list.json')):
    if str(i) in F: continue
    r=U.loc[i]; hit=None
    for s in (f'{r.sd} {sp(r.gk)} {r.dong}',f'{r.dong} 행정복지센터 {sp(r.gk)}',f'{r.dong}사무소 {sp(r.gk)}',f'{r.dong} 우체국 {sp(r.gk)}'):
        o=subprocess.run(['curl','-s','-m','30','-A','kspaiw27-robot-sim/1.0 (best5218@korea.kr)','https://nominatim.openstreetmap.org/search?'+urllib.parse.urlencode({'q':s,'format':'jsonv2','limit':5,'countrycodes':'kr','accept-language':'ko'})],capture_output=True,text=True).stdout; time.sleep(1.2)
        try: j=json.loads(o)
        except Exception: j=[]
        for x in j:
            la,lo=float(x['lat']),float(x['lon'])
            if x.get('category')!='boundary' and r.dong[:-1] in x.get('name','')+x.get('display_name','') and km(la,lo,*A[(r.sd,r.gk)])<40: hit=[la,lo,x.get('name')]; break
        if hit: break
    F[str(i)]=hit; print(i,r.gk,r.dong,hit,flush=True); json.dump(F,open(f,'w'),ensure_ascii=False)
