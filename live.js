/* 실시간 판단: 지금 이곳에 불이 났다고 할 때, 날씨를 받아 와 AI가 불이 얼마나 더 탈지 예측하고, 로봇이 현장에서 활동할 시간을 계산해 어디까지 보낼지 정한다 */
const D=window.D,V=D.ev,M=window.AI,$=q=>document.querySelector(q);
/* 나무 300그루를 그대로 옮긴 계산. z: 열 순서대로 놓은 값(없으면 NaN) */
function trees(m,z){let s=m.base;for(const [f,th,l,r,v,mi] of m.T){let k=0;while(f[k]>=0){const u=z[f[k]];k=(Number.isNaN(u)||u==null?mi[k]:Math.fround(u)<=th[k])?l[k]:r[k]}s+=v[k]}return 1/(1+Math.exp(-s))}
/* 첫 판단: 신고 정보로, 신고 뒤 T분에 타고 있을 확률. 재판단: 현장 보고까지 넣어, 앞으로 h분 뒤에 타고 있을 확률 */
export const first=(x,T)=>trees(M.P0,[Math.log(Math.max(T,7)),...x]),again=(x,h)=>trees(M.LM,[Math.log(h),...x]);
const GN=D.g.n,HB={},OWN={};V.t.forEach((t,i)=>{const h=V.h[i],k=(t%1440)/180|0;(HB[h]??={})[k]=V.mu[i]/1e6;const o=OWN[V.g[i]]??={};o[V.own[i]]=(o[V.own[i]]||0)+1});
const pos=D.hqb.map(a=>{const o={};a.forEach((j,i)=>o[j]=i);return o});
const med=a=>{const b=a.slice().sort((x,y)=>x-y);return b[b.length>>1]};
const DEP=med(V.dep.filter((_,i)=>V.ok[i])),CRW=M.crew;
const km=(a,b,c,d)=>{const r=Math.PI/180,x=(d-b)*r*Math.cos((a+c)/2*r),y=(c-a)*r;return 6371*Math.hypot(x,y)};
export const S={g:-1,la:0,lo:0,place:'',st2:'',fu:1,fd:0,ta:0,ar:0,wx:null,road:null,rs:[],lam:null,q:5,el:0,ct:-1,fl:1,cap:90};
let X;const kst=()=>{const n=new Date(Date.now()+9*36e5);return{h:n.getUTCHours(),m:n.getUTCMinutes(),mo:n.getUTCMonth()+1,d:n.getUTCDate(),w:(n.getUTCDay()+6)%7}};
const DIR=['북','북동','동','남동','남','남서','서','북서'],SPD=v=>v<4.5?'0~4 m/s':v<8.5?'5~8 m/s':v<12.5?'9~12 m/s':v<17.5?'13~17 m/s':'18 m/s 이상';
function feats(m){const p=M.place[S.place],k=kst(),w=S.wx,mo=M.mon[k.mo],e=(c,n)=>M.enc[c][n]??M.mu,s=M.st[S.st2]||{st1:'',st3:''},o={
  fu:S.fu,fd:S.fd,ar:Math.log1p(S.ar),ta:Math.log1p(S.ta),temp:w?w.t:mo[0],hum:w?w.h:mo[1],hour:k.h+k.m/60,mon:k.mo,dow:k.w,dist:M.g.dist[S.g],mg:p.mg,mu_:p.mu_,ins:p.ins,
  e_place:e('place',S.place),e_mid:e('mid',p.mid),e_st1:e('st1',s.st1),e_st2:e('st2',S.st2),e_st3:e('st3',s.st3),e_state:e('state','사용중'),e_spec:e('spec',p.spec),e_hq:M.hq[S.hq],e_gk:M.g.gk[S.g],e_cen:M.g.cen[S.g],e_wd:e('wd',w?w.dir:'NONE'),e_ws:e('ws',w?SPD(w.v):'0~4 m/s')};
  return m.cols.map(c=>{if(!(c in o))throw Error('열 없음 '+c);return o[c]})}
/* 지금 할 판단에서, 편도 w분 거리의 로봇이 현장에서 활동할 것으로 예상되는 시간(분): 도달한 때부터 배터리 90분 안에 불이 타고 있을 확률을 10분 간격으로 더한다. b는 소방대 도착 30분 안에 도달할 때 더하는 가산(분). 신고 때는 소방대가 신고 6분 뒤에 도착한다고 본다 */
const climb=()=>(S.fl>1?S.fl-1:S.fl<0?-S.fl:0)*5.27046/.1/60;
function expect(){const f=curve(),m=new Map(),c=climb(),n=S.cap/10,P=w=>{const k=Math.round(w*20);let v=m.get(k);if(v==null)m.set(k,v=f(w));return v};const soon=w=>(S.el?S.el:DEP-6)+w+S.q+c<=30,E=w=>{let e=0,a=P(w+c);for(let u=1;u<=n;u++){const b=P(w+c+10*u);e+=5*(a+b);a=b}return e};return{e:E,b:w=>soon(w)?SIM.KAP*P(w+c):0}}
function curve(){if(!S.el){const x=feats(M.P0);return w=>first(x,DEP+w+S.q)}const t=CRW+S.el,c=S.ct<0?NaN:Math.min(S.ct,t-1),x=[Math.log(t),S.el,CRW,c,S.ct<0?0:1,...feats(M.LM)];return w=>again(x,w+S.q)}
function robots(){const k=kst(),mu=HB[S.hq]?.[k.h/3|0]??1,x=D.X[S.g][S.hq],own=OWN[S.g]?+Object.entries(OWN[S.g]).sort((a,b)=>b[1]-a[1])[0][0]:-1,n={};for(const j of D.plan.new)if(D.b.h[j]===S.hq)n[j]=(n[j]||0)+1;
  return Object.keys(n).map(j=>({j:+j,own:+j===own,w:x[pos[S.hq][j]]/1000*mu})).filter(r=>r.w>=0).sort((a,b)=>a.w-b.w)}
const inLand=(x,y)=>D.land.some(r=>{let c=false;for(let i=0,j=r.length-1;i<r.length;j=i++){const [a,b]=r[i],[d,e]=r[j];if((b>y)!==(e>y)&&x<(d-a)*(y-b)/(e-b)+a)c=!c}return c});
export function near(la,lo){let b=-1,d=1e9;for(let i=0;i<GN.length;i++){const e=km(la,lo,D.g.la[i],D.g.lo[i]);if(e<d&&D.X[i]&&Object.keys(D.X[i]).length){d=e;b=i}}return b}
const hm=n=>String(n).padStart(2,'0');
let seq=0;
function none(t){S.g=-1;S.rs=[];++seq;$('#lvw').textContent=t;$('#lvr').innerHTML='';X&&X()}
export async function pick(la,lo,g){if(g==null&&!inLand(lo,la)&&km(la,lo,D.g.la[near(la,lo)],D.g.lo[near(la,lo)])>3){none('그곳은 바다입니다. 육지를 누르거나 읍면동 이름을 적으세요.');return}S.g=g??near(la,lo);S.lam=null;$('#lvc').innerHTML='';S.la=la;S.lo=lo;S.hq=+Object.keys(D.X[S.g]).sort((a,b)=>Math.max(...D.X[S.g][b])-Math.max(...D.X[S.g][a]))[0];S.road=null;S.wx=null;$('#lvq').value=GN[S.g];show();const my=++seq;
  /* 날씨와 도로 경로는 그 자리에서 받아 온다. 연결되지 않으면 이달 평균과 저장된 주행시간을 쓴다 */
  const get=async u=>{const c=new AbortController(),t=setTimeout(()=>c.abort(),7000);try{const r=await fetch(u,{signal:c.signal});return r.ok?await r.json():null}catch{return null}finally{clearTimeout(t)}};
  get(`https://api.open-meteo.com/v1/forecast?latitude=${la.toFixed(3)}&longitude=${lo.toFixed(3)}&current=temperature_2m,relative_humidity_2m,wind_speed_10m,wind_direction_10m&wind_speed_unit=ms&timezone=Asia%2FSeoul`).then(async j=>{let c=j&&j.current,sr='Open-Meteo';if(!c){const q=await get(`https://api.met.no/weatherapi/locationforecast/2.0/compact?lat=${la.toFixed(3)}&lon=${lo.toFixed(3)}`),z=q&&q.properties&&q.properties.timeseries[0].data.instant.details;if(z){sr='MET Norway';c={temperature_2m:z.air_temperature,relative_humidity_2m:Math.round(z.relative_humidity),wind_speed_10m:z.wind_speed,wind_direction_10m:z.wind_from_direction}}}if(my!==seq)return;S.wsrc=sr;S.wx=c?{t:c.temperature_2m,h:c.relative_humidity_2m,v:c.wind_speed_10m,dir:DIR[Math.round(c.wind_direction_10m/45)%8],at:(c.time||new Date(Date.now()+9*36e5).toISOString()).slice(11,16)}:false;show()});
  const r=S.rs[0];if(r)get(`https://router.project-osrm.org/route/v1/driving/${D.b.lo[r.j]},${D.b.la[r.j]};${lo.toFixed(5)},${la.toFixed(5)}?overview=full&geometries=geojson`).then(j=>{if(my!==seq)return;const q=j&&j.routes&&j.routes[0];S.road=q?{P:q.geometry.coordinates,km:q.distance/1000}:false;show()});}
export function show(){if(S.g<0)return;const lam=S.lam??D.lamH.ai.new['20'][S.hq],X_=expect(),f=d=>X_.e(d)+X_.b(d),k=kst(),w=S.wx;S.rs=robots();S.rs.forEach(r=>{r.p=X_.e(r.w);r.bn=X_.b(r.w);r.need=lam*r.w;r.go=r.p+r.bn>=r.need});S.f=f;
  let R=0;for(let d=1;d<=150;d+=1){if(f(d)<lam*d)break;R=d}S.range=R;
  $('#lvt').value=(lam*100).toFixed(0);$('#lvto').textContent=`편도 주행시간의 ${lam.toFixed(2)}배${S.lam==null?' (논문에서 이 본부의 기준)':''}`;$('#lveo').textContent=S.el?`소방대 도착 후 ${S.el}분`:'소방대가 출동할 때';$('#lvct').disabled=!S.el;
  $('#lvw').innerHTML=`지금 ${k.mo}월 ${k.d}일 ${hm(k.h)}:${hm(k.m)}. `+(w?`기온 ${w.t}℃, 습도 ${w.h}%, ${w.dir}풍 ${w.v}m/s (${w.at} 관측, ${S.wsrc})`:w===false?`날씨를 받지 못해 ${k.mo}월 평균 기온 ${M.mon[k.mo][0]}℃, 습도 ${M.mon[k.mo][1]}%로 계산합니다.`:'날씨를 받는 중입니다.');
  const b=S.rs[0];if(!b){$('#lvr').innerHTML='<p class="lab">이 지역으로 갈 수 있는 로봇이 없습니다.</p>';X&&X();return}
  const XM=Math.max(40,Math.min(120,Math.ceil(Math.max(R*1.25,b.w*1.2)/20)*20)),W=300,H=150,l=34,bt=120,sx=d=>l+(W-l-8)*d/XM,sy=p=>bt-(bt-8)*Math.min(p/(S.cap+40),1);let c='';for(let d=0;d<=XM;d+=XM/60)c+=(c?'L':'M')+sx(d).toFixed(1)+' '+sy(f(d)).toFixed(1);const e1=Math.min(XM,(S.cap+40)/lam),mn=v=>v.toFixed(0)+'분';
  $('#lvr').innerHTML=`<p class="dec ${b.go?'y':'n'}">${b.go?'로봇을 보냅니다':S.el?'이번에도 보내지 않습니다':'지금은 보내지 않습니다'}</p><p class="why">이 화재에는 편도 <b>${R>=150?'150분 넘게':R.toFixed(0)+'분까지'}</b> 보냅니다. 가장 가까운 ${D.b.n[b.j]} 로봇은 편도 ${mn(b.w)} 거리입니다. 불이 꺼지기 전에 활동할 것으로 예상되는 시간은 ${mn(b.p)}${b.bn>=.5?`이고 이른 도달 가산은 ${mn(b.bn)}이어서, 둘을 더하면`:'으로,'} 필요한 ${mn(b.need)}${b.go?' 이상입니다.':'보다 짧습니다.'}</p>
  <svg viewBox="0 0 ${W} ${H}" role="img" aria-label="편도 주행시간에 따른 예상 활동시간과 필요한 활동시간">${R>0?`<rect x="${l}" y="8" width="${sx(Math.min(R,XM))-l}" height="${bt-8}" fill="#55b7ff" opacity=".12"/>`:''}${[0,30,60,90,120].map(v=>`<line x1="${l}" x2="${W-8}" y1="${sy(v)}" y2="${sy(v)}" stroke="#2a343b"/><text x="${l-5}" y="${sy(v)+4}" text-anchor="end">${v}</text>`).join('')}${[0,.25,.5,.75,1].map(u=>`<text x="${sx(u*XM)}" y="${bt+14}" text-anchor="middle">${(u*XM).toFixed(0)}</text>`).join('')}<text x="${(l+W)/2}" y="${H-3}" text-anchor="middle">편도 주행시간(분)</text><line x1="${sx(0)}" y1="${sy(0)}" x2="${sx(e1)}" y2="${sy(lam*e1)}" stroke="#ffd23f" stroke-width="2" stroke-dasharray="5 4"/><path d="${c}" fill="none" stroke="#ff5a3c" stroke-width="2.5"/>${S.rs.slice(0,4).filter(r=>r.w<=XM).map((r,i)=>`<circle cx="${sx(r.w)}" cy="${sy(r.p+r.bn)}" r="${i?3.5:5.5}" fill="${r.go?'#55b7ff':'#7d8890'}" stroke="#0d1114"/>`).join('')}</svg>
  <p class="lab">빨간 선은 로봇이 현장에서 활동할 것으로 예상되는 시간에 이른 도달 가산을 더한 값(분), 노란 점선은 그 거리까지 가려면 필요한 값입니다. 가산은 소방대 도착 30분 안에 도달할 수 있을 때만 더하므로 빨간 선이 한 번 꺾입니다. 빨간 선이 위에 있는 구간이 이 화재의 출동 범위입니다. ${S.el?'':'소방대가 도착하면 현장 보고를 받아 5분마다 다시 정합니다.'}</p>
  <table><tr><td>로봇</td><td>편도</td><td>예상 활동</td><td>가산</td><td>필요</td><td></td></tr>${S.rs.slice(0,4).map(r=>`<tr class="${r.go?'':'off'}"><td>${D.b.n[r.j]}</td><td>${r.w.toFixed(0)}분</td><td>${mn(r.p)}</td><td>${r.bn>=.5?mn(r.bn):''}</td><td>${mn(r.need)}</td><td>${r.go?'보냄':'보류'}</td></tr>`).join('')}</table>
  <p class="lab">${S.road?`지도에 보이는 길은 지금 OSRM에서 받은 도로 ${S.road.km.toFixed(1)}km입니다. `:S.road===false?'도로 경로를 받지 못해 곧은 선으로 이었습니다. ':''}판단에는 소방차의 실제 주행으로 보정해 저장한 주행시간을 씁니다. 지금의 교통 상황은 넣지 않았습니다.</p>`;X&&X()}
export function layers(dk){const L=[],pl=D.plan.new,b=S.rs[0];L.push(new dk.ScatterplotLayer({id:'lb',data:pl.map(j=>({j,txt:`${D.b.n[j]}<br>로봇 대기`})),getPosition:d=>[D.b.lo[d.j],D.b.la[d.j]],getRadius:7,radiusUnits:'pixels',getFillColor:[255,210,63],stroked:true,getLineColor:[13,17,20],lineWidthUnits:'pixels',getLineWidth:2,pickable:true}));
  if(S.g<0||!b)return L;const P=S.road?[[D.b.lo[b.j],D.b.la[b.j]],...S.road.P,[S.lo,S.la]]:[[D.b.lo[b.j],D.b.la[b.j]],[S.lo,S.la]];
  L.push(new dk.PathLayer({id:'lr',data:[P],getPath:d=>d,getColor:b.go?[85,183,255,255]:[150,160,168,200],getWidth:5,widthUnits:'pixels',jointRounded:true,capRounded:true,updateTriggers:{getColor:b.go}}));
  L.push(new dk.ScatterplotLayer({id:'lf',data:[S],getPosition:d=>[d.lo,d.la],getRadius:10,radiusUnits:'pixels',getFillColor:[255,90,60],stroked:true,getLineColor:[255,255,255],lineWidthUnits:'pixels',getLineWidth:2.5}));return L}
export function init(redraw,fly){X=redraw;const pn=Object.keys(M.place),by={};pn.forEach(n=>(by[M.place[n].mid]??=[]).push(n));
  $('#lvp').innerHTML=Object.keys(by).sort((a,b)=>by[b].reduce((s,n)=>s+M.place[n].n,0)-by[a].reduce((s,n)=>s+M.place[n].n,0)).map(m=>`<optgroup label="${m}">${by[m].sort((a,b)=>M.place[b].n-M.place[a].n).map(n=>`<option>${n}</option>`).join('')}</optgroup>`).join('');
  $('#lvs').innerHTML=Object.keys(M.st).sort((a,b)=>M.st[b].n-M.st[a].n).map(n=>`<option>${n}</option>`).join('');$('#lvd').innerHTML=GN.map(n=>`<option value="${n}">`).join('');
  const set=()=>{const p=M.place[S.place];S.st2=M.st[p.st2]?p.st2:Object.keys(M.st)[0];S.fu=Math.max(p.fu,1);S.fd=p.fd;S.ta=p.ta;S.ar=p.ar;$('#lvs').value=S.st2;for(const k of ['fu','fd','ta','ar'])$('#lv_'+k).value=S[k]};
  S.place=pn.filter(n=>M.place[n].mid==='공장시설').sort((a,b)=>M.place[b].n-M.place[a].n)[0]||pn[0];$('#lvp').value=S.place;set();
  $('#lvp').onchange=e=>{S.place=e.target.value;set();show()};$('#lvs').onchange=e=>{S.st2=e.target.value;show()};for(const k of ['fu','fd','ta','ar'])$('#lv_'+k).oninput=e=>{const v=+e.target.value;if(Number.isFinite(v)&&v>=0){S[k]=k==='fu'?Math.max(Math.min(v,130),1):v;show()}};
  $('#lvt').oninput=e=>{S.lam=+e.target.value/100;show()};$('#lve').oninput=e=>{S.el=+e.target.value;if(!S.el){S.ct=-1;$('#lvct').value='-1'}show()};$('#lvct').onchange=e=>{S.ct=+e.target.value;show()};
  const go=i=>{pick(D.g.la[i],D.g.lo[i],i);fly(D.g.lo[i],D.g.la[i])};
  $('#lv_fl').oninput=e=>{const v=Math.round(+e.target.value);if(Number.isFinite(v)&&v){S.fl=Math.max(-10,Math.min(v,130));show()}};
  $('#lvq').onchange=e=>{const v=e.target.value.trim();if(!v)return;const c=search(v);if(c.length===1){go(c[0]);return}none(c.length?'같은 이름이 여러 곳입니다. 아래에서 고르세요.':'그 이름의 읍면동을 찾지 못했습니다. 시군구와 읍면동 이름을 함께 적거나 지도를 누르세요.');$('#lvc').innerHTML=c.slice(0,14).map(i=>`<button data-g="${i}">${LB[i]}</button>`).join('')};
  $('#lvc').onclick=e=>{const i=e.target.dataset.g;if(i!=null)go(+i)};}
/* 장소 이름: 시도 이름을 줄여 본부 이름과 맞추고, 동 번호는 있어도 없어도 찾는다 */
const SD=[...['서울','부산','대구','인천','광주','대전','울산','세종'].map(x=>[x+'시',x]),['서울특별시','서울'],['광역시',''],['특별자치시',''],['특별자치도',''],['경기도','경기'],['강원도','강원'],['충청북도','충북'],['충청남도','충남'],['전라북도','전북'],['전라남도','전남'],['경상북도','경북'],['경상남도','경남'],['제주도','제주']];
const HN=GN.map((_,i)=>D.X[i]?Object.keys(D.X[i]).map(h=>D.hq[h]+(D.hq[h]==='창원'?'경남':'')).join(''):''),LB=GN.map((n,i)=>`${D.X[i]?Object.keys(D.X[i]).map(h=>D.hq[h]).join('·'):''} ${n}`),nn=t=>t.replace(/제?\d+/g,''),KEY=GN.map((n,i)=>(HN[i]+n).replace(/ /g,''));
export function search(v){for(const [a,b] of SD)v=v.replace(new RegExp(a+'(?=\\s|$)'),b);const t=v.split(/\s+/).filter(Boolean),ok=[...KEY.keys()].filter(i=>D.X[i]&&Object.keys(D.X[i]).length),m=f=>ok.filter(i=>t.every(x=>f(KEY[i]).includes(f(x))));const e=ok.filter(i=>GN[i]===v.trim());if(e.length)return e;const a=m(x=>x);if(a.length)return a;return m(nn)}
