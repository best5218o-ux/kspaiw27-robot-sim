import {Site} from './site.js';
const D=window.D,V=D.ev,N=SIM.N,RT=window.ROUTES||{},$=q=>document.querySelector(q),dk=window.deck;
const PR=new URLSearchParams(location.search).has('print');if(PR){document.body.classList.add('print')}
const T0=Date.UTC(2025,0,1),YR=525600,pct=x=>x.toFixed(1)+'%',pad=n=>String(n).padStart(2,'0');
const COL=PR?{fire:[214,60,30],rob:[214,140,0],hit:[20,95,190],chg:[120,80,200],miss:[150,158,164]}:{fire:[255,90,60],rob:[255,210,63],hit:[85,183,255],chg:[182,156,255],miss:[125,136,144]};
const PN={new:'제안 배치: 소방서 40곳에 1대씩',two:'제안 배치에서 대구·강원·제주만 2대씩',special:'특수대응단 21곳에 40대',mclp:'기존 모형: 최대 커버리지 40곳',all:'소방서 242곳에 1대씩(상한)'};
const st={plan:'new',q:5,lag:0,lim:0,t:0,on:false,spd:20,mode4:false,view:'map'};
let R,RS,cum,cumS;
const opt=()=>({q:st.q,lag:st.lag,lim:st.lim||1e9});
/* 화재는 신고 순서. 누적값은 완진(또는 도달) 시점이 아니라 신고 순서로 센다 */
function calc(){
  R=SIM.run(D.plan[st.plan],opt());RS=SIM.run(D.plan.special,{q:st.q});
  const mk=r=>{const a=new Int32Array(N+1),b=new Int32Array(N+1),c=new Int32Array(N+1);for(let i=0;i<N;i++){a[i+1]=a[i]+(V.ok[i]?1:0);b[i+1]=b[i]+r.hit[i];c[i+1]=c[i]+r.early[i]}return{a,b,c}};
  cum=mk(R);cumS=mk(RS);$('#qo').textContent=st.q+'분';$('#lo').textContent=st.lag+'분';hist();dirty=true}
const at=t=>{let a=0,b=N;while(a<b){const m=a+b>>1;V.t[m]<=t?a=m+1:b=m}return a};
/* 경로: 받은 도로 모양이 있으면 쓰고, 없으면 직선 */
const cache=new Map();
function dec(s){let i=0,x=0,y=0,o=[];const g=()=>{let r=0,h=0,b;do{b=s.charCodeAt(i++)-63;r|=(b&31)<<h;h+=5}while(b>=32);return r&1?~(r>>1):r>>1};while(i<s.length){y+=g();x+=g();o.push([x/1e4,y/1e4])}return o}
function route(b,g){const k=b+'_'+g;let r=cache.get(k);if(r)return r;const p=RT[k]?dec(RT[k]):[];p.unshift([D.b.lo[b],D.b.la[b]]);p.push([D.g.lo[g],D.g.la[g]]);const c=[0];for(let i=1;i<p.length;i++)c.push(c[i-1]+Math.hypot((p[i][0]-p[i-1][0])*.805,p[i][1]-p[i-1][1]));r={p,c,L:c.at(-1)||1e-9,real:!!RT[k]};cache.set(k,r);return r}
function along(r,f){f=Math.min(Math.max(f,0),1)*r.L;let i=1;while(i<r.c.length-1&&r.c[i]<f)i++;const u=(f-r.c[i-1])/((r.c[i]-r.c[i-1])||1),a=r.p[i-1],b=r.p[i];return{i,q:[a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u]}}
/* t 시각의 상태 */
function trip(r,i,t){ // 로봇이 맡은 화재 i의 단계
  const s=V.t[i]+r.S[i],W=r.W[i],a=s+W,E=V.t[i]+Math.min(V.out[i],2880),en=a+r.q;
  if(t<s)return null;
  if(r.hit[i]){if(t<a)return{k:'go',f:(t-s)/W};if(t<en)return{k:'set',f:1};if(t<E)return{k:'in',f:1};if(t<E+W)return{k:'back',f:1-(t-E)/W};if(t<E+W+r.rest)return{k:'chg',f:0};return null}
  const x=Math.max(E,s);if(t<Math.min(a,x))return{k:'go',f:(t-s)/W};if(t<x)return{k:'set',f:1};const u=Math.min(Math.max(E-s,0),W);if(t<x+u)return{k:'back',f:(u-(t-x))/W};return null}
function snap(t){const hi=at(t),fires=[],trips=[],busy=new Map();
  for(let i=hi-1;i>=0&&V.t[i]>t-6000;i--){const e=V.t[i]+Math.min(Math.max(V.out[i],1),2880);if(e>t)fires.push(i);
    if(R.who[i]>=0&&!busy.has(R.who[i])){const p=trip(R,i,t);if(p){busy.set(R.who[i],p.k);trips.push({i,...p})}}}
  return{hi,fires,trips,busy}}
/* 지도 */
const map=new maplibregl.Map({container:'map',center:[127.85,35.45],zoom:6.5,pitch:48,bearing:-8,maxPitch:75,minZoom:5.4,maxZoom:17,attributionControl:{compact:true},localIdeographFontFamily:'"IBM Plex Sans KR","Malgun Gothic",sans-serif',canvasContextAttributes:{antialias:true},
 style:{version:8,glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',sources:{pv:{type:'geojson',data:{type:'Feature',properties:{},geometry:{type:'MultiLineString',coordinates:D.poly}}},dem:{type:'raster-dem',tiles:[new URL('../dem/',location.href).href+'{z}/{x}/{y}.png'],tileSize:256,minzoom:5,maxzoom:8,bounds:[124.3,32.9,131.2,39],encoding:'terrarium',attribution:'지형 <a href="https://registry.opendata.aws/terrain-tiles/">Terrain Tiles</a>'},sea:{type:'geojson',data:{type:'Feature',properties:{},geometry:{type:'Polygon',coordinates:[[[110,25],[145,25],[145,45],[110,45],[110,25]],...D.land]}}},land:{type:'geojson',data:{type:'Feature',properties:{},geometry:{type:'MultiPolygon',coordinates:D.land.map(r=>[r])}}}},
 layers:[{id:'bg',type:'background',paint:{'background-color':'#0b1013'}},{id:'land',type:'fill',source:'land',paint:{'fill-color':'#34434d'}},{id:'hs',type:'hillshade',source:'dem',maxzoom:12,paint:{'hillshade-exaggeration':.6,'hillshade-shadow-color':'#0c1418','hillshade-highlight-color':'#7d929f','hillshade-accent-color':'#1a252b'}},{id:'sea',type:'fill',source:'sea',paint:{'fill-color':'#0d1519'}},{id:'edge',type:'line',source:'pv',paint:{'line-color':'#7f919c','line-width':.7,'line-opacity':.7}}]}});
window.MAP=map;
if(PR)map.on('style.load',()=>{map.setPaintProperty('bg','background-color','#fff');map.setPaintProperty('sea','fill-color','#ffffff');map.setPaintProperty('land','fill-color','#e3e8eb');map.setPaintProperty('hs','hillshade-shadow-color','#9aa7af');map.setPaintProperty('hs','hillshade-highlight-color','#ffffff');map.setPaintProperty('hs','hillshade-accent-color','#c3ccd1');map.setPaintProperty('edge','line-color','#8d9aa3')});
map.on('load',()=>{map.setTerrain({source:'dem',exaggeration:2.2});
  fetch('https://tiles.openfreemap.org/planet').then(r=>r.json()).then(j=>{ // 가까이 볼 때의 도로와 건물(OpenStreetMap)
    map.addSource('om',{type:'vector',tiles:j.tiles,maxzoom:14,attribution:'<a href="https://openfreemap.org">OpenFreeMap</a> © <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'});
    const L=(id,sl,f,c,w,mz)=>map.addLayer({id,type:'line',source:'om','source-layer':sl,minzoom:mz,filter:['in',['get','class'],['literal',f]],layout:{'line-cap':'round'},paint:{'line-color':c,'line-width':['interpolate',['exponential',1.5],['zoom'],7,w*.35,12,w*1.3,16,w*7]}});
    map.addLayer({id:'wt',type:'fill',source:'om','source-layer':'water',minzoom:8,paint:{'fill-color':'#101c22'}},'sea');
    L('r3','transportation',['minor','service'],'#2a343b',.8,13);L('r2','transportation',['secondary','tertiary'],'#33404a',1,10.5);L('r1','transportation',['motorway','trunk','primary'],'#45545f',1.4,7);
    map.addLayer({id:'bld',type:'fill-extrusion',source:'om','source-layer':'building',minzoom:13.5,paint:{'fill-extrusion-color':['interpolate',['linear'],['coalesce',['get','render_height'],6],0,'#33414b',40,'#4a5c69',120,'#6b8191'],'fill-extrusion-height':['coalesce',['get','render_height'],6],'fill-extrusion-base':['coalesce',['get','render_min_height'],0],'fill-extrusion-opacity':.85}});
    map.addLayer({id:'pl',type:'symbol',source:'om','source-layer':'place',minzoom:8.5,filter:['in',['get','class'],['literal',['city','town','suburb','quarter']]],layout:{'text-field':['coalesce',['get','name:ko'],['get','name']],'text-font':['Noto Sans Regular'],'text-size':12},paint:{'text-color':'#b5c1c9','text-halo-color':'#0b1013','text-halo-width':1.4}});
  }).catch(()=>{})});
map.on('zoom',()=>{const z=map.getZoom(),w=z>10.5?0:2.2;if(map.__e!==w&&map.isStyleLoaded()){map.__e=w;map.setTerrain(w?{source:'dem',exaggeration:w}:null)}dirty=true});
const ov=new dk.MapboxOverlay({interleaved:false,layers:[],getTooltip:null,onHover:tip,onClick:o=>{const i=o.object&&o.object.i;if(i!=null)openSite(i)}});map.addControl(ov);
const gname=i=>D.g.n[V.g[i]],hm=t=>{const d=new Date(T0+t*6e4);return`${pad(d.getUTCHours())}:${pad(d.getUTCMinutes())}`},day=t=>{const d=new Date(T0+t*6e4);return`${d.getUTCMonth()+1}월 ${d.getUTCDate()}일`};
const KN={go:'출동 중',set:'세팅 중',in:'현장 투입',back:'복귀 중',chg:'충전 중'};
function tip(o){const e=$('#tip'),x=o.object;if(!x||(!x.txt&&x.i==null)){e.hidden=true;return}
  e.innerHTML=x.txt||`${gname(x.i)}, ${D.pl[V.pl[x.i]]}<br>신고 ${day(V.t[x.i])} ${hm(V.t[x.i])}, 완진까지 ${V.out[x.i]}분${R.who[x.i]>=0?`<br>${D.b.n[R.plan[R.who[x.i]]]} 로봇 ${R.hit[x.i]?`${Math.round(R.A[x.i]+R.q)}분에 도달`:'완진 전 도달 못 함'}`:'<br>보낼 로봇 없음'}<br>누르면 현장을 봅니다`;e.hidden=false;const m=$('#map').getBoundingClientRect();e.style.left=Math.min(m.left+o.x+14,innerWidth-270)+'px';e.style.top=m.top+o.y+14+'px'}
let dirty=true,last=0,shown=-1;
const mpp=()=>78271.5*Math.cos(36*Math.PI/180)/2**map.getZoom();
function layers(){const s=snap(st.t),u=mpp(),L=[],now=st.t,near=map.getZoom()>10.5;
  const bs=[];const cnt={};R.plan.forEach((b,r)=>{(cnt[b]??=[]).push(r)});for(const b in cnt){const f=cnt[b].filter(r=>!s.busy.has(r)).length;bs.push({b:+b,n:cnt[b].length,f,txt:`${D.b.n[b]}<br>로봇 ${cnt[b].length}대, 대기 ${f}대`})}
  if(st.mode4){ // 시공간: 높이 = 시각, 최근 하루
    const W=1440,H=u*250/W,z=t=>Math.max(0,(t-(now-W))*H),lo=at(now-W-2880),fs=[],ps=[];
    for(let i=lo;i<s.hi;i++){const a=V.t[i],e=Math.min(a+Math.max(V.out[i],3),now);if(e<now-W)continue;const p=[D.g.lo[V.g[i]],D.g.la[V.g[i]]];fs.push({i,a:[...p,z(a)],b:[...p,z(e)],c:R.hit[i]?COL.hit:V.ok[i]?COL.fire:COL.miss,h:R.hit[i]});
      if(R.who[i]>=0){const r=route(R.plan[R.who[i]],V.g[i]),t0=a+R.S[i],t1=Math.min(t0+R.W[i],now);if(t1>now-W&&t0<now){const f=(t1-t0)/R.W[i],h=along(r,f),P=[];for(let k=0;k<h.i;k++)P.push([...r.p[k],z(t0+R.W[i]*r.c[k]/r.L)]);P.push([...h.q,z(t1)]);if(R.hit[i]||t1===now)ps.push({i,P,c:R.hit[i]?COL.rob:COL.miss})}}}
    L.push(new dk.LineLayer({id:'bb',data:bs,getSourcePosition:d=>[D.b.lo[d.b],D.b.la[d.b],0],getTargetPosition:d=>[D.b.lo[d.b],D.b.la[d.b],W*H],getColor:PR?[190,130,0,110]:[255,210,63,70],getWidth:1.5}));
    L.push(new dk.LineLayer({id:'fz',data:fs,getSourcePosition:d=>d.a,getTargetPosition:d=>d.b,getColor:d=>[...d.c,235],getWidth:PR?9:4,pickable:true}));
    L.push(new dk.PathLayer({id:'pz',data:ps,getPath:d=>d.P,getColor:d=>[...d.c,230],getWidth:PR?5:2.4,widthUnits:'pixels',billboard:true,pickable:true}));
    const tk=[];for(let k=0;k<=4;k++){const tt=now-W+k*W/4;tk.push({p:[130.2,37.9,z(tt)],s:PR?`${k*6} h`:`${day(tt)} ${hm(tt)}`})}
    L.push(new dk.LineLayer({id:'ax',data:[0],getSourcePosition:()=>[130.2,37.9,0],getTargetPosition:()=>[130.2,37.9,W*H],getColor:PR?[60,70,76]:[165,177,185],getWidth:PR?3:1.5}));
    L.push(new dk.TextLayer({id:'at',data:tk,getPosition:d=>d.p,getText:d=>d.s,getSize:PR?30:13,getColor:PR?[20,24,28]:[238,242,244],getTextAnchor:'start',getPixelOffset:[8,0],characterSet:'auto',fontFamily:'IBM Plex Sans KR, Malgun Gothic, sans-serif'}));
  }else{
    const old=[];for(let i=s.hi-1;i>=0&&V.t[i]>now-1440*3;i--)if(V.ok[i]&&V.t[i]+V.out[i]<=now)old.push(i);
    L.push(new dk.ScatterplotLayer({id:'old',data:old,getPosition:i=>[D.g.lo[V.g[i]],D.g.la[V.g[i]]],getRadius:3,radiusUnits:'pixels',getFillColor:i=>[...(R.hit[i]?COL.hit:COL.miss),Math.round(210*(1-(now-V.t[i])/4320))+20],updateTriggers:{getFillColor:now}}));
    const pf=[],pd=[],hd=[];for(const p of s.trips){if(p.k==='chg')continue;const r=route(R.plan[R.who[p.i]],V.g[p.i]),h=along(r,p.f);if(p.k!=='set'&&p.k!=='in'){pf.push({P:r.p,k:p.k});const q=r.p.slice(0,h.i);q.push(h.q);pd.push({P:q,k:p.k})}hd.push({i:p.i,q:h.q,k:p.k})}
    L.push(new dk.PathLayer({id:'pf',data:pf,getPath:d=>d.P,getColor:[255,210,63,75],getWidth:2,widthUnits:'pixels'}));
    L.push(new dk.PathLayer({id:'pd',data:pd,getPath:d=>d.P,getColor:d=>d.k==='go'?[255,210,63,255]:[182,156,255,220],getWidth:3.4,widthUnits:'pixels',jointRounded:true,capRounded:true}));
    L.push(new dk.ColumnLayer({id:'bs',data:bs,getPosition:d=>[D.b.lo[d.b],D.b.la[d.b]],radius:4.5*u,diskResolution:4,angle:45,getElevation:d=>(d.f?7+5*d.f:3)*u,getFillColor:d=>d.f?[255,210,63,255]:[110,98,45,255],pickable:true,updateTriggers:{getElevation:[now,u],getFillColor:now}}));
    const rb=new Map(s.trips.filter(p=>p.k==='in').map(p=>[p.i,1]));
    L.push(new dk.ColumnLayer({id:'fr',data:s.fires.map(i=>({i})),getPosition:d=>[D.g.lo[V.g[d.i]],D.g.la[V.g[d.i]]],radius:(near?5:3.4)*u,diskResolution:12,getElevation:d=>(V.ok[d.i]?Math.min(14+17*Math.log2(1+(now-V.t[d.i])/6),120):10)*u,getFillColor:d=>rb.has(d.i)?[85,183,255,240]:V.ok[d.i]?[255,90,60,235]:[190,120,95,170],pickable:true,updateTriggers:{getElevation:[now,u],getFillColor:now}}));
    L.push(new dk.ScatterplotLayer({id:'hd',data:hd,getPosition:d=>d.q,getRadius:6,radiusUnits:'pixels',stroked:true,lineWidthUnits:'pixels',getLineWidth:2,getLineColor:[13,17,20],getFillColor:d=>d.k==='back'?[182,156,255]:d.k==='in'?[85,183,255]:[255,210,63],pickable:true}));
    if(near)L.push(new dk.TextLayer({id:'bn',data:bs,getPosition:d=>[D.b.lo[d.b],D.b.la[d.b]],getText:d=>D.b.n[d.b],getSize:14,getColor:[255,235,170],getPixelOffset:[0,16],characterSet:'auto',fontFamily:'IBM Plex Sans KR, Malgun Gothic, sans-serif',outlineWidth:3,outlineColor:[13,17,20],fontSettings:{sdf:true}}));
  }
  ov.setProps({layers:L});return s}
function panel(s){const a=cum.a[s.hi]||1,p=100*cum.b[s.hi]/a,q=100*cumS.b[s.hi]/a;
  $('#kL').textContent=`1월 1일부터 ${day(st.t)}까지 화재 ${cum.a[s.hi].toLocaleString()}건`;$('#k1').textContent=pct(p);$('#k2').textContent=pct(100*cum.c[s.hi]/a);$('#kc').textContent=st.plan==='special'?`한 해 전체 ${pct(R.p)}`:`같은 때 특수대응단 배치 ${pct(q)} · 한 해 전체 ${pct(R.p)} 대 ${pct(RS.p)}`;
  const c={go:0,set:0,in:0,back:0,chg:0};for(const k of s.busy.values())c[k]++;const m=R.plan.length,w=m-s.busy.size,g=[['대기',w,'#5d6b74'],['출동·세팅',c.go+c.set,'var(--rob)'],['현장',c.in,'var(--hit)'],['복귀·충전',c.back+c.chg,'var(--chg)']];
  $('#rob').innerHTML=g.map(x=>`<i style="flex:0 0 ${100*x[1]/m}%;background:${x[2]}"></i>`).join('');let sl=$('.stl');if(!sl){sl=document.createElement('div');sl.className='stl';$('#kpi').append(sl)}sl.innerHTML=g.map(x=>`<span><i style="background:${x[2]}"></i>${x[0]} ${x[1]}</span>`).join('');
  $('#nn').textContent=s.fires.length+'건';const tk=new Map(s.trips.map(p=>[p.i,p]));
  $('#list').innerHTML=s.fires.slice().sort((x,y)=>V.t[x]-V.t[y]).slice(0,14).map(i=>{const p=tk.get(i);return`<button data-i="${i}"><span>${gname(i)}</span><b>${Math.floor(st.t-V.t[i])}분째</b><small>${p?`${D.b.n[R.plan[R.who[i]]]} 로봇 ${KN[p.k]}`:R.who[i]<0?'보낼 로봇 없음':V.t[i]+R.S[i]>st.t?'신고 접수':'로봇 복귀'}</small></button>`}).join('')||'<p class="lab">진행 중인 화재가 없습니다.</p>'}
function clock(){$('#dt').textContent=day(st.t)+` (${'일월화수목금토'[new Date(T0+st.t*6e4).getUTCDay()]})`;$('#tm').textContent=hm(st.t);if(document.activeElement!==$('#seek')||st.on)$('#seek').value=st.t}
function hist(){const c=$('#hist'),r=c.getBoundingClientRect(),d=devicePixelRatio||1;if(!r.width)return;c.width=r.width*d;c.height=r.height*d;const g=c.getContext('2d');g.scale(d,d);const n=new Float32Array(365),h=new Float32Array(365);for(let i=0;i<N;i++)if(V.ok[i]){const k=Math.min(V.t[i]/1440|0,364);n[k]++;h[k]+=R.hit[i]}const M=Math.max(...n),w=r.width/365;for(let k=0;k<365;k++){const y=n[k]/M*r.height,z=h[k]/M*r.height;g.fillStyle='#3a4750';g.fillRect(k*w,r.height-y,Math.max(w-.6,.6),y);g.fillStyle='#55b7ff';g.fillRect(k*w,r.height-z,Math.max(w-.6,.6),z)}}
let pt=0;function frame(ts){const d=Math.min((ts-last)/1000,.1);last=ts;if(st.view==='map'){if(st.on){st.t+=d*st.spd;if(st.t>=YR-1){st.t=YR-1;play(false)}dirty=true}if(dirty){dirty=false;const s=layers();clock();if(ts-pt>180||!st.on){panel(s);pt=ts}}}requestAnimationFrame(frame)}
function play(v){st.on=v;$('#play').textContent=v?'❚❚':'▶';$('#play').setAttribute('aria-label',v?'멈춤':'재생')}
$('#play').onclick=()=>play(!st.on);$('#seek').oninput=e=>{st.t=+e.target.value;dirty=true};$('#spd').onchange=e=>st.spd=+e.target.value;
$('#plan').innerHTML=Object.keys(PN).filter(k=>D.plan[k]).map(k=>`<option value="${k}">${PN[k]}</option>`).join('');$('#plan').onchange=e=>{st.plan=e.target.value;calc()};
$('#lim').onclick=e=>{if(e.target.dataset.l==null)return;st.lim=+e.target.dataset.l;lims();calc()};const lims=()=>document.querySelectorAll('#lim button').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.l===st.lim));lims();
$('#q').oninput=e=>{st.q=+e.target.value;calc()};$('#lag').oninput=e=>{st.lag=+e.target.value;calc()};
$('#v3').textContent='위에서 보기';$('#v3').onclick=()=>{const f=map.getPitch()>10;map.easeTo({pitch:f?0:52,bearing:f?0:-12});$('#v3').textContent=f?'입체로 보기':'위에서 보기'};
$('#v4').onclick=()=>{st.mode4=!st.mode4;$('#v4').setAttribute('aria-pressed',st.mode4);if(st.mode4)map.easeTo({center:[127.9,36.7],zoom:6.35,pitch:60,bearing:-16});dirty=true};
$('#home').onclick=()=>map.easeTo({center:[127.85,35.45],zoom:6.5,pitch:48,bearing:-8});
$('#list').onclick=e=>{const b=e.target.closest('button');if(b)openSite(+b.dataset.i)};
const J=D.jump||[];$('#jump').innerHTML='<option value="">시점 이동</option>'+J.map((j,k)=>`<option value="${k}">${j.s}</option>`).join('');$('#jump').onchange=e=>{if(e.target.value==='')return;st.t=J[+e.target.value].t;dirty=true;e.target.value=''};
addEventListener('resize',()=>{hist();site&&site.resize();dirty=true});
/* 화면 전환 */
let site;function view(v){st.view=v;document.querySelectorAll('#top nav button').forEach(b=>b.setAttribute('aria-selected',b.dataset.v===v));for(const k of ['site','res','how'])$('#'+k).hidden=k!==v;$('#tip').hidden=true;if(v==='res')results();if(v==='site'){play(false);if(!site){site=new Site({D,V,gname,day,hm,get R(){return R},get RS(){return RS},PN,st});site.open(D.feat[0])}site.show(true)}else{site&&site.show(false);dirty=true}}
$('#top nav').onclick=e=>{const v=e.target.dataset.v;if(v)view(v)};
function openSite(i){view('site');site.open(i)}
/* 결과 비교 */
function results(){const o=opt(),row=(n,p,x,me)=>{const r=SIM.run(D.plan[p],{...o,lim:1e9,...x});let l=0,k=0;for(let i=0;i<N;i++)if(V.ok[i]&&V.out[i]>=60){l++;k+=r.hit[i]}let c=0,m=0;for(let i=0;i<N;i++)if(V.ok[i]&&V.ctl[i]>=0){c++;if(r.who[i]>=0&&r.A[i]+r.q<V.ctl[i])m++}const miss=100*(r.go-r.h)/r.go;return`<tr class="${me?'me':''}"><td>${n}</td><td>${r.per.toFixed(2)}</td><td>${pct(miss)}</td><td>${pct(r.p10)}</td><td>${pct(100*m/c)}</td><td>${pct(r.p)}</td><td>${pct(100*k/l)}</td></tr>`};
  const cur=(p,l)=>st.plan===p&&st.lim===l,Q=[0,2,4,5,6,8,10,12,14,16,18,20],ser=(p,x)=>Q.map(q=>SIM.run(D.plan[p],{...o,lim:1e9,...x,q}).p),ln=[[ser('new',{}),'#ffd23f','제안 배치, 전역'],[ser('new',{lim:10}),'#ff9d3f','제안 배치, 편도 10분'],[ser('special',{}),'#8c9aa3','특수대응단 배치']];
  const LM=[2,5,10,15,20,30,40,60,90],a1=LM.map(l=>SIM.run(D.plan.new,{...o,lim:l})),plot=(X,S,xl)=>{const l=44,r=500,t=12,b=230,mx=X.at(-1),x=v=>l+(r-l)*v/mx,y=v=>b-(b-t)*v/70;let s='';for(const v of [0,20,40,60])s+=`<line x1="${l}" x2="${r}" y1="${y(v)}" y2="${y(v)}" stroke="#2a343b"/><text x="${l-6}" y="${y(v)+4}" text-anchor="end">${v}%</text>`;for(const v of X.filter((_,i)=>i%2===0))s+=`<text x="${x(v)}" y="${b+18}" text-anchor="middle">${v}</text>`;s+=`<text x="${(l+r)/2}" y="${b+38}" text-anchor="middle">${xl}</text>`;S.forEach(([v,c,n],i)=>{s+=`<path d="${v.map((q,k)=>(k?'L':'M')+x(X[k]).toFixed(1)+' '+y(q).toFixed(1)).join('')}" fill="none" stroke="${c}" stroke-width="3" ${i===S.length-1?'stroke-dasharray="7 5"':''}/>`});return`<svg viewBox="0 0 520 280" role="img">${s}</svg><p>${S.map(q=>`<span style="color:${q[1]}">━ ${q[2]}</span>`).join(' &nbsp; ')}</p>`};
  $('#res').innerHTML=`<h2>배치와 출동 범위에 따른 결과</h2><p>2025년 건축물 화재 ${R.n.toLocaleString()}건을 지금 고른 세팅 시간(${st.q}분)과 출발 지연(${st.lag}분)으로 이 화면에서 다시 계산한 값입니다.</p><div style="overflow:auto"><table><thead><tr><th>배치와 범위</th><th>1대당 하루 출동</th><th>완진 전 미도달 출동</th><th>소방대 도착 후 10분 이내</th><th>초진 전</th><th>완진 전</th><th>1시간 이상 지속된 화재</th></tr></thead><tbody>${row('특수대응단 배치, 전역','special',{},cur('special',0))}${row('기존 모형, 전역','mclp',{},cur('mclp',0))}${row('제안 배치, 편도 10분','new',{lim:10},cur('new',10))}${row('제안 배치, 편도 20분','new',{lim:20},cur('new',20))}${row('제안 배치, 편도 40분','new',{lim:40},cur('new',40))}${row('제안 배치, 전역','new',{},cur('new',0))}${D.plan.two?row('제안 배치, 대구·강원·제주 2대','two',{},cur('two',0)):''}${D.plan.cmd?row('소방서 40곳, 관할만','cmd',{lim:-1},false):''}${row('소방서 242곳 모두, 전역','all',{},cur('all',0))}</tbody></table></div><div class="two"><div><h3>세팅 시간과 완진 전 도달률</h3>${plot(Q,ln,'세팅 시간(분)')}</div><div><h3>출동 범위와 도달률(제안 배치)</h3>${plot(LM,[[a1.map(r=>r.p),'#ffd23f','완진 전'],[a1.map(r=>r.p10),'#ff5a3c','소방대 도착 후 10분 이내']],'편도 한도(분)')}</div></div>`}
$('#how').innerHTML=window.HOWTO||'';
calc();st.t=D.start||J[0]?.t||0;dirty=true;requestAnimationFrame(frame);window.APP={st,get R(){return R},get RS(){return RS},snap,route,openSite,view,calc,trip,redraw:()=>{dirty=true},get site(){return site}};
