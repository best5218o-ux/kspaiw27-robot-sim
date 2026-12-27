"""작동검사: 엔진 대조(C와 자바스크립트), 규칙 검사, 지도·따라가기·현장·실시간 판단 조작. 인수: 주소"""
import sys,json,os,math
from playwright.sync_api import sync_playwright
U=sys.argv[1]; ONLY=os.environ.get('ONLY'); HERE=os.path.dirname(os.path.abspath(__file__)); C=json.load(open(os.path.join(HERE,'check.json'))); A=json.load(open(os.path.join(HERE,'aicheck.json'))); n=bad=0
def ok(name,c):
    global n,bad; n+=1
    if not c: bad+=1; print('실패',name,flush=True)
with sync_playwright() as p:
    px=os.environ.get('HTTPS_PROXY'); b=p.chromium.launch(args=['--use-gl=angle','--use-angle=swiftshader','--ignore-gpu-blocklist','--enable-unsafe-swiftshader'],proxy={'server':px,'bypass':'127.0.0.1'} if px else None)
    g=b.new_context(viewport={'width':1280,'height':760},ignore_https_errors=True).new_page(); g.set_default_timeout(120000); er=[]; g.on('pageerror',lambda e:er.append(str(e)[:200])); g.goto(U); g.wait_for_function('window.APP&&APP.R'); J=g.evaluate
    R=J('''K=>{const o={};for(const k of K){const [p,m,b,v]=k.split("|"),z=m==="all"?0:(v==="H"?D.lamH:D.lam)[m][p][b],x=m==="all"?{mode:"fix",lim:1e9}:m==="fix"?{mode:"fix",lim:z}:m==="two"?{mode:"two",lim:z[0],w:z[1],l2:z[2]}:{mode:m,lam:z};if(v==="v1")Object.assign(x,{q:3,lag:4,rest:0,f:1.2});if(v==="v2")Object.assign(x,{stair:.4,cap:60});if(v==="v3")Object.assign(x,{cap:180});const r=SIM.run(D.plan[p],x);o[k]=[r.h,r.e30,r.go,r.rn,r.drv,r.act,r.n20??r.e20.reduce((a,b)=>a+b,0)]}return o}''',list(C))
    for k in C:
        for a,c,m in zip(R[k],C[k],('도달','30분내','출동','재판단','주행','활동','20분내')): ok(f'{k} {m} {a} {c}',abs(a-c)<=3)
    F=lambda x:[None if (v is None or v!=v) else v for v in x]
    d=J('async a=>{const m=await import("./live.js"),n=x=>x.map(v=>v==null?NaN:v);return[a.x.map((x,i)=>m.first(n(x),a.T[i])),a.x2.map((x,i)=>m.again(n(x),a.h[i]))]}',dict(x=[F(x) for x in A['x']],T=A['T'],x2=[F(x) for x in A['x2']],h=A['h']))
    e1,e2=[[abs(a-b) for a,b in zip(d[i],A[k])] for i,k in ((0,'p'),(1,'p2'))]; ok(f'신고 때 모형 {max(e1):.4f}, 평균 {sum(e1)/len(e1):.5f}',max(e1)<.02 and sum(e1)/len(e1)<.001); ok(f'현장 보고 모형 {max(e2):.4f}, 평균 {sum(e2)/len(e2):.5f}',max(e2)<.03 and sum(e2)/len(e2)<.003); print('모형 차이',max(e1),max(e2))
    V=J('''(()=>{const r=APP.R,V=D.ev,N=SIM.N;let a=0,b=0,c=0,d=0,e=0,f=0,h=0,m=0,last={};for(let i=0;i<N;i++){if(i&&V.t[i]<V.t[i-1])a++;const w=r.who[i];if(w<0)continue;if(r.hit[i]&&r.ent[i]>=V.out[i])b++;if(!r.hit[i]&&V.ok[i]&&r.ent[i]<Math.min(V.out[i],2880))c++;if(D.b.h[r.plan[w]]!==V.h[i])d++;if(r.re[i]&&r.S[i]<SIM.crew(i)+4.99)h++;if(r.re[i]&&r.S[i]>=V.out[i])m++}const J=[];for(let i=0;i<N;i++)if(r.who[i]>=0)J.push([V.t[i]+r.S[i],i]);J.sort((x,y)=>x[0]-y[0]);for(const [s,i] of J){const w=r.who[i];if(last[w]&&s<last[w]-1e-6)e++;const E=V.t[i]+Math.min(V.out[i],2880);last[w]=r.hit[i]?V.t[i]+r.end[i]+r.W[i]+120:Math.max(E,s)}for(const k in ROUTES){const [x,y]=k.split("_");const q=APP.route(+x,+y);if(q.p.some(p=>p[0]<124||p[0]>132||p[1]<32.5||p[1]>39))f++}return[a,b,c,d,h,m,e,f]})()''')
    for k,v in zip(('신고 순서','도달인데 완진 뒤','미도달인데 완진 전','다른 본부로 출동','현장 보고 전에 다시 판단','꺼진 뒤 출동','일이 끝나기 전에 다시 출동','경로가 국외'),V): ok(k+f' {v}',v==0)
    ok('배치 대수',J('[D.plan.new,D.plan.special,D.plan.mclp].every(a=>a.length===40)')); ok('배치 중복 없음',J('new Set(D.plan.new).size===40')); ok('활동은 배터리 시간까지',J('(()=>{const r=APP.R;for(let i=0;i<SIM.N;i++)if(r.hit[i]&&(r.end[i]-r.ent[i]>90.001||r.end[i]<r.ent[i]||r.end[i]>D.ev.out[i]+1e-6))return false;return true})()')); ok('배치 본부 18곳',J('new Set(D.plan.new.map(b=>D.b.h[b])).size===18')); ok('기록된 바람',J('D.ev.wd.length===SIM.N&&D.ev.wd.every(x=>x>=-1&&x<8)&&D.ev.ws.every(x=>x>=-1&&x<5)'))
    S=lambda i,v:g.evaluate('([i,v])=>{const e=document.querySelector(i);e.value=v;e.dispatchEvent(new Event("input"));e.dispatchEvent(new Event("change"))}',[i,v])
    for q in (0,3,10,20,5): S('#q',q); ok(f'세팅 {q}',J(f'APP.R.q==={q}&&document.querySelector("#qo").textContent==="{q}분"'))
    for k,B in enumerate((5,10,15,20,25,30,35,40)): S('#bud',k); ok(f'주행시간 단계 {B}',J(f'APP.st.bud==={B}&&document.querySelector("#budo").textContent.includes("{B}분")')); r=J('[APP.R.act,APP.RS.act,APP.R.drv,APP.RS.drv]'); ok(f'{B}분 활동시간이 AI에서 김 {r}',r[0]>r[1]); ok(f'{B}분 주행시간이 같음 {r}',abs(r[2]/r[3]-1)<.03 or B<=5)
    S('#bud',3)
    for l in ('tab','once','two','fix','all','ai'): g.click(f'#lim button[data-l="{l}"]'); ok('방법 '+l,J(f'APP.st.mode==="{l}"&&APP.R.mode==="{"fix" if l=="all" else l}"'))
    h=J('APP.R.act'); g.select_option('#per','all'); ok('전국 합계만 같게',abs(J('APP.R.act')-C['new|ai|20'][5])<3); g.select_option('#per','hq'); ok('본부마다 같게',J('APP.R.act')==h and abs(h-C['new|ai|20|H'][5])<3)
    q=J('''(()=>{const r=APP.R,f=APP.RS,a=D.hq.map(()=>[0,0]);for(let i=0;i<SIM.N;i++){if(r.hit[i])a[D.ev.h[i]][0]+=r.end[i]-r.ent[i];if(f.hit[i])a[D.ev.h[i]][1]+=f.end[i]-f.ent[i]}return a.map(x=>x[0]/x[1]-1)})()'''); ok(f'본부별 증가 {min(q):.3f}~{max(q):.3f}',len(q)==18 and min(q)>-.005 and sum(x>.0005 for x in q)>=17); q=J('[APP.R.p20,APP.RS.p20,APP.R.p30,APP.RS.p30]'); ok(f'이른 도달률이 고정 범위보다 낮지 않음 {q}',q[0]>q[1]-.1 and q[2]>q[3]-.1)
    for i,v in (('#rest','0'),('#slow','1.5'),('#stair','0.4'),('#bat','60')): h=J('APP.R.h'); S(i,v); ok(f'조건 {i}',J('APP.R.h')!=h)
    ok('같은 이름의 요소 없음',J('[...document.querySelectorAll("[id]")].map(e=>e.id).length==new Set([...document.querySelectorAll("[id]")].map(e=>e.id)).size'))
    S('#rest','120');S('#slow','1');S('#stair','0.1');S('#bat','90'); ok('조건을 되돌림',J('APP.R.h')==C['new|ai|20|H'][0])
    for k in ('special','mclp','all','new'): g.select_option('#plan',k); ok('배치 '+k,J(f'APP.R.plan===D.plan["{k}"]'))
    t=J('APP.st.t'); J('document.querySelector("#play").click()'); g.wait_for_timeout(2500); ok('재생',J('APP.st.t')>t); J('document.querySelector("#play").click()'); t=J('APP.st.t'); g.wait_for_timeout(600); ok('멈춤',J('APP.st.t')==t)
    for i in range(3): g.select_option('#jump',str(i)); ok(f'시점 {i}',J(f'APP.st.t===D.jump[{i}].t'))
    g.wait_for_timeout(3000); s=J('(()=>{const s=APP.snap(APP.st.t);return[s.fires.length,s.trips.length,document.querySelectorAll("#list button").length,APP.M3.S.fires.length]})()'); ok('목록 수',s[2]==min(s[0],14)); ok('연기 수',s[3]==s[0]); ok('로봇 수 이하',s[1]<=40)
    J('(APP.st.t=D.jump[1].t+60*13,APP.redraw())'); g.wait_for_timeout(2500); ok('밤',J('APP.M3.el<-6&&MAP.getPaintProperty("sat","raster-brightness-max")<.2')); J('(APP.st.t=D.jump[1].t+60*3,APP.redraw())'); g.wait_for_timeout(2500); ok('낮',J('APP.M3.el>10&&MAP.getPaintProperty("sat","raster-brightness-max")>.95'))
    J('document.querySelector("#bg").click()'); ok('그날의 위성사진',J('MAP.getLayoutProperty("day","visibility")==="visible"')); J('document.querySelector("#bg").click()')
    J('document.querySelector("#v4").click()'); g.wait_for_timeout(2500); ok('시공간 보기',J('APP.st.mode4')); J('document.querySelector("#v4").click()')
    J('document.querySelector("#fol").click()'); g.wait_for_function('APP.FL',timeout=60000); g.wait_for_timeout(6000); ok('따라가기 시작',J('APP.FL.m>0&&MAP.getZoom()>16&&APP.FL.r.p.length>10')); ok('따라가기 글',J('/로봇차가 .+ 가는 중/.test(document.querySelector("#fct").textContent)&&/남은 거리/.test(document.querySelector("#fcs").textContent)'))
    i=J('APP.FL.i'); J('(()=>{const f=APP.FL;f.k=f.cut.length-1;f.m=f.r.L-2})()'); g.wait_for_function('!APP.FL',timeout=60000); g.wait_for_function('APP.site&&APP.site.ready',timeout=90000); ok('도착하면 현장으로',J(f'APP.site.i==={i}&&!document.querySelector("#site").hidden&&APP.site.S[APP.site.shot].cap==="로봇 도착"'))
    J('APP.site.hold=true'); J('APP.view("map")')
    if s[0]: J('document.querySelector("#list button")?.click()'); g.wait_for_timeout(800); ok('목록에서 현장으로',J('!document.querySelector("#site").hidden'))
    J('APP.view("live")'); g.wait_for_timeout(9000); ok('실시간 판단 결과',J('/보냅니다|보내지 않습니다/.test(document.querySelector("#lvr").textContent)')); print('실시간 연결: 도로',J('!!APP.LV.S.road'),'날씨',J('!!APP.LV.S.wx'))
    for nm in ('화성시 서신면','종로구','제주시','부산시'):
        g.fill('#lvq',nm); g.press('#lvq','Enter'); g.wait_for_timeout(2500); ok('장소 찾기 '+nm,J('n=>{const q=n.replace(/ |시$/g,""),b=[...document.querySelectorAll("#lvc button")].map(x=>x.textContent.replace(/ /g,"")),g=APP.LV.S.g;return b.some(x=>x.includes(q))||(g>=0&&D.g.n[g].replace(/ /g,"").includes(q))||(n==="부산시"&&g>=0&&D.g.la[g]<35.45&&D.g.lo[g]>128.7)}',nm))
    J('(()=>{const j=APP.LV.near(35.2,128.68);APP.LV.pick(D.g.la[j],D.g.lo[j],j)})()'); g.wait_for_timeout(4000); print('날씨',J('JSON.stringify([APP.LV.S.wx,APP.LV.S.wsrc])')); g.fill('#lv_ta','50000'); g.wait_for_timeout(300); ok('면적을 바꾸면 다시 계산',J('APP.LV.S.ta===50000')); h=J('document.querySelector("#lvr").textContent'); S('#lve',40); g.wait_for_timeout(300); ok('시간이 지나 다시 판단',J('document.querySelector("#lvr").textContent')!=h); h=J('document.querySelector("#lvr").textContent'); S('#lvct','30'); g.wait_for_timeout(300); ok('초진 보고를 넣으면 달라짐',J('document.querySelector("#lvr").textContent')!=h)
    J('APP.view("site")')
    for i in J('D.feat'):
        J(f'(APP.site.hold=true,APP.site.open({i}),1)'); g.wait_for_timeout(200); g.wait_for_function('APP.site.ready',timeout=90000)
        for k in range(J('APP.site.S.length')): J(f'(()=>{{const s=APP.site;s.setCam("auto");s.shot={k};s.su=.5;const q=s.S[{k}];s.t=(q.a+q.z)/2;s.snapCam=true;s.draw(.5);return 1}})()')
        for c in ('street','sky','robot','free'): J(f'(()=>{{const s=APP.site;s.setCam("{c}");s.t=s.o?Math.min(s.o.e+.6,s.max):s.out/2;s.draw(.5);return 1}})()')
        ok(f'현장 {i}',J(f'APP.site.i==={i}&&document.querySelectorAll("#mk span").length>=4')); ok(f'현장 도달 {i}',J(f'(!!APP.site.o&&APP.site.o.hit)===!!APP.R.hit[{i}]')); ok(f'현장 화면 {i}',J('(()=>{const s=APP.site;s.setCam("auto");s.shot=1;s.draw(.1);const c=document.createElement("canvas");c.width=64;c.height=40;const g=c.getContext("2d");g.drawImage(s.r.domElement,0,0,64,40);const d=g.getImageData(0,0,64,40).data;let a=0,b=0;for(let i=0;i<d.length;i+=4){a+=d[i];b+=d[i]*d[i]}a/=2560;return Math.sqrt(b/2560-a*a)>8})()'))
    J('APP.view("res")'); g.wait_for_timeout(1500); ok('결과표',J('document.querySelectorAll("#res tbody tr").length>=18')); x=J('[...document.querySelectorAll("#res tr.me td")].at(-3)?.textContent'); ok('결과표와 엔진 '+str(x),x==J('APP.R.p.toFixed(1)+"%"')); ok('도달 확률 기준의 옛 글 없음',J('!/필요한 확률|도달할 때 타고 있을 확률/.test(document.body.textContent)'))
    J('APP.view("how")'); ok('방법',J('document.querySelector("#how").textContent.length>1500')); ok('「닿」 없음',J('!document.documentElement.innerHTML.includes("\\ub2ff")'))
    g.set_viewport_size({'width':390,'height':844}); J('APP.view("map")'); g.wait_for_timeout(2500); ok('휴대전화 가로 넘침',J('document.documentElement.scrollWidth<=392')); g.screenshot(path='/tmp/s_m.png'); J('(APP.site.hold=false,APP.view("site"))'); g.wait_for_timeout(4000); g.screenshot(path='/tmp/s_ms.png')
    ok('오류 없음 '+str(er[:2]),not er); b.close()
print(f'{bad} 실패 / {n}')
