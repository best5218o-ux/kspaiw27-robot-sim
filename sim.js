/* 브라우저 안 모의계산. C 엔진(sim21.c)과 같은 규칙이며 test15.py가 두 결과를 대조한다.
   판단: 소방대가 출동할 때 신고 정보로 한 번, 소방대가 도착한 뒤에는 불이 꺼질 때까지 5분마다 현장 보고로 다시.
   보내는 조건: 예상 활동시간 E + 이른 도달 가산 κp ≥ 기준 λ × 편도 주행시간 d. 기준(lam, lim, w, l2)은 값 하나이거나 본부 18곳의 값이다. E는 도달한 뒤 배터리 운용시간(cap분) 안에 불이 계속 타고 있을 시간의 기댓값이다.
   p는 도달할 때 불이 타고 있을 확률이다. 가산값 κ는 소방대 도착 20분 안과 30분 안에 도달할 때 더하며, 30분 가산값은 공동주택에서 더 크다. 신고 때는 소방대가 언제 도착할지 모르므로 도착 중앙값 6분을 쓴다. */
(function(){
const D=window.D,V=D.ev,N=V.t.length,PB=window.PRB,GT=PB.G,K=GT.length,HZ=PB.HZ,NH=HZ.length;
const rd=(s,j)=>((s.charCodeAt(2*j)-35)*90+s.charCodeAt(2*j+1)-35)/8000;
const lG=GT.map(Math.log),lH=HZ.map(Math.log),OFF=new Int32Array(N+1);for(let i=0;i<N;i++)OFF[i+1]=OFF[i]+PB.lc[i];
const ip=(x,g,f)=>{const n=g.length;if(x<=g[0])return f(0);if(x>=g[n-1])return f(n-1);let k=1;while(g[k]<x)k++;const u=(x-g[k-1])/(g[k]-g[k-1]);return f(k-1)*(1-u)+f(k)*u};
/* 신고 정보만으로: 신고 뒤 T분에 타고 있을 확률 */
const prob=(i,T)=>ip(Math.log(Math.max(T,7)),lG,k=>rd(PB.s,i*K+k));
/* 현장 보고로: k번째 재판단 때, 앞으로 h분 뒤에도 타고 있을 확률 */
const later=(i,k,h)=>ip(Math.log(h),lH,z=>rd(PB.q,(OFF[i]+k-1)*NH+z));
const crew=i=>Math.max(V.crew[i],V.dep[i]);
/* 비율표: AI 대신 2021~2024년 화재의 용도, 신고 뒤 지난 시간, 초진 뒤 지난 시간별 지속 비율을 쓴다 */
const RT=D.rt,dg=(v,a)=>{let k=0;while(k<a.length&&v>=a[k])k++;return k};
const probT=(i,T)=>ip(Math.log(Math.max(T,7)),lG,k=>RT.pa[RT.u0[i]*K+k]/8000);
const laterT=(i,k,h)=>{const t=crew(i)+5*k,c=V.ctl[i],x=Math.min(dg(t,RT.eb)-1,RT.eb.length-1),z=c>0&&c<=t?dg(t-c,RT.cb):0,o=((RT.u[i]*6+x)*8+z)*NH;return ip(Math.log(h),lH,j=>RT.q[o+j]/8000)};
/* 신고 뒤 s분에 할 수 있는 가장 최근 판단으로 본 확률. d는 그때부터 도달까지(분) */
function at(i,s,d){const k=Math.min(Math.floor((s-crew(i))/5),PB.lc[i]);return k>=1?later(i,k,d):prob(i,s+d)}
/* 예상 활동시간(분): 도달(신고 뒤 s분에서 h분 뒤)한 때부터 cap분까지, 불이 타고 있을 확률을 10분 간격으로 더한다 */
function work(i,k,s,h,cap,tab){const L=tab?laterT:later,F=tab?probT:prob,n=Math.round(cap/10),p=u=>k?L(i,k,h+10*u):F(i,s+h+10*u);let e=0,a=p(0);for(let u=1;u<=n;u++){const b=p(u);e+=5*(a+b);a=b}return e}
/* 이른 도달 가산(분): 소방대 도착 20분 안과 30분 안에 도달하면 각각 가산값 × (도달할 때 타고 있을 확률)을 더한다. 30분 가산값은 공동주택과 그 밖의 화재가 다르다. 가산값은 2021~2024년 화재에서 도달 건수가 고정 범위보다 줄지 않게 정한 값이다(D.kap) */
const APT=D.pl.indexOf('공동주택'),apt=i=>V.pl[i]===APT,gain=(z,a,s,c,h)=>{const e=c==null?s+h-6:s+h-c;return(e<=20?z[0]:0)+(e<=30?z[a?1:2]:0)},bonus=(i,k,s,h,kap,tab)=>{const g=kap?kap*gain(D.kap[tab?'tab':'ai'],apt(i),s,k?crew(i):null,h):0;return g?g*(k?(tab?laterT:later)(i,k,h):(tab?probT:prob)(i,s+h)):0};
const kAt=(i,s)=>Math.max(0,Math.min(Math.floor((s-crew(i))/5),PB.lc[i])),stairs=(i,v)=>v?V.sf[i]*5.27046/v/60:0;
const pos=D.hqb.map(a=>{const o={};a.forEach((j,i)=>o[j]=i);return o});
const evc=new Map();
function events(lag,once){const key=lag+'|'+once;let r=evc.get(key);if(r)return r;const M=N*64,a=new Float64Array(N+(once?0:OFF[N]));let n=0;
  for(let i=0;i<N;i++){const s0=V.dep[i]+lag;a[n++]=(V.t[i]+s0)*M+i*64;if(!once)for(let k=1;k<=PB.lc[i];k++)a[n++]=(V.t[i]+Math.max(crew(i)+5*k,s0))*M+i*64+k}
  a.sort();if(evc.size>6)evc.clear();evc.set(key,a);return a}
/* o.mode: 'ai' 다시 판단, 'tab' AI 대신 비율표로 다시 판단, 'once' 출동할 때 한 번만, 'fix' 관할과 편도 lim분 이내, 'two' 관할과 편도 lim분 이내에 보내고 신고 w분 뒤에도 초진되지 않았으면 편도 l2분까지 */
function run(plan,o={}){
  const q=o.q??5,lag=o.lag??0,rest=o.rest??120,f=o.f??1,stair=o.stair??.1,cap=o.cap??90,kap=o.kap??1,mode=o.mode||'fix',at_=(v,d)=>Array.isArray(v)?h=>v[h]:()=>v??d,limH=at_(o.lim,1e9),lamH=at_(o.lam),w2H=at_(o.w,20),l2H=at_(o.l2,40),m=plan.length,fr=new Float64Array(m).fill(-1e18),ev=events(lag,mode!=='ai'&&mode!=='two'&&mode!=='tab'),M=N*64,watch=o.watch??-1,log=[];
  const by=D.hq.map((_,h)=>{const a=[];plan.forEach((j,r)=>{if(D.b.h[j]===h)a.push([r,j,pos[h][j]])});return a});
  const who=new Int16Array(N).fill(-1),S=new Float64Array(N),A=new Float64Array(N).fill(1e9),W=new Float64Array(N),hit=new Uint8Array(N),early=new Uint8Array(N),e20=new Uint8Array(N),near=new Int16Array(N).fill(-1),re=new Uint8Array(N),ent=new Float64Array(N).fill(1e9),end=new Float64Array(N).fill(1e9);
  let n=0,h=0,e30=0,n20=0,go=0,rn=0,drv=0,act=0;for(let i=0;i<N;i++)n+=V.ok[i];
  for(let z=0;z<ev.length;z++){
    const v=ev[z],now=Math.floor(v/M),r0=v-now*M,i=Math.floor(r0/64),k=r0-i*64;if(who[i]>=0)continue;
    const s=now-V.t[i],E=Math.min(Math.max(V.out[i],0),2880),hx=D.X[V.g[i]][V.h[i]];if(k&&(!V.ok[i]||E<=s))continue;if(!k)S[i]=s;
    let bd=1e18,b=-1,bo=false;if(hx)for(const [r,j,c] of by[V.h[i]]){if(fr[r]>now)continue;let x=hx[c]/1000;if(x<0)continue;const own=j===V.own[i];x*=V.mu[i]/1e6*f;if(own&&V.ov[i]>=0)x=V.ov[i]/1e4*f;if(x<bd){bd=x;b=r;bo=own}}
    if(b<0){if(i===watch)log.push({s,k,b:-1});continue}
    const hq=V.h[i],lim=limH(hq),lam=lamH(hq),w2=w2H(hq),l2=l2H(hq);
    near[i]=b;W[i]=bd;A[i]=s+bd;const sd=stairs(i,stair);let send,p=null,bn=0,need=null;
    if(mode==='fix')send=bo||bd<=lim;else if(mode==='two'){const t=crew(i)+5*k,c=V.ctl[i];send=k?t>=w2&&!(c>0&&c<=t)&&bd<=l2:bo||bd<=lim}else{p=work(i,k,s,bd+q+sd,cap,mode==='tab');bn=bonus(i,k,s,bd+q+sd,kap,mode==='tab');need=lam*bd;send=p+bn>=need}
    if(i===watch)log.push({s,k,b,bd,p,bn,need,own:bo,send});
    if(!send)continue;go++;if(k){rn++;re[i]=k}const a=s+bd,en=a+q+sd,rem=E-s;who[i]=b;S[i]=s;ent[i]=en;
    if(V.ok[i]&&en<E){hit[i]=1;h++;if(en<=crew(i)+30){early[i]=1;e30++}if(en<=crew(i)+20){e20[i]=1;n20++}const z=Math.min(E,en+cap);end[i]=z;act+=z-en;fr[b]=V.t[i]+z+bd+rest;drv+=2*bd}
    else{const bk=rem>0?Math.min(rem,bd):0;fr[b]=V.t[i]+Math.max(E,s)+bk;drv+=2*bk}
  }
  let l=0,lh=0,sh=0;for(let i=0;i<N;i++)if(V.ok[i]){if(V.out[i]>=60){l++;lh+=hit[i]}else sh+=hit[i]}
  return{lag0:lag,n,h,e30,go,rn,drv:drv/60,act:act/60,end,cap,stair,near,who,S,A,W,ent,hit,early,e20,re,plan,q,rest,mode,lam:o.lam==null?null:i=>lamH(V.h[i]),lim:o.lim,log,l,lh,p:100*h/n,pl:100*lh/l,ps:100*sh/(n-l),p30:100*e30/n,n20,p20:100*n20/n,per:go/m/365};
}
window.SIM={run,N,gain,APT,prob,later,at,crew,work,bonus,laterT,probT,kAt,stairs,lc:PB.lc};
})();
