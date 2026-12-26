/* 브라우저 안 모의계산. C 엔진(sim10.c)과 같은 규칙이며 test10.py가 두 결과를 대조한다. */
(function(){
const D=window.D,V=D.ev,N=V.t.length,NB=D.b.la.length;
const pos=D.hqb.map(a=>{const o={};a.forEach((j,i)=>o[j]=i);return o});
function run(plan,o={}){
  const q=o.q??5,lag=o.lag??0,lim=o.lim??1e9,rest=o.rest??120,f=o.f??1,m=plan.length,fr=new Float64Array(m).fill(-1e18);
  const by=D.hq.map((_,h)=>{const a=[];plan.forEach((j,r)=>{if(D.b.h[j]===h)a.push([r,j,pos[h][j]])});return a});
  const who=new Int16Array(N).fill(-1),S=new Float64Array(N),A=new Float64Array(N).fill(1e9),W=new Float64Array(N),hit=new Uint8Array(N),early=new Uint8Array(N);
  let n=0,h=0,e10=0,go=0,back=0;
  for(let i=0;i<N;i++){
    if(V.ok[i])n++;
    const s=V.dep[i]+lag,E=Math.min(Math.max(V.out[i],0),2880),hx=D.X[V.g[i]][V.h[i]];let bd=1e18,b=-1;S[i]=s;
    if(hx)for(const [r,j,k] of by[V.h[i]]){
      if(fr[r]>V.t[i]+s)continue;let x=hx[k]/1000;if(x<0)continue;const own=j===V.own[i];x*=V.mu[i]/1e6*f;if(own&&V.ov[i]>=0)x=V.ov[i]/1e4*f;
      if(!own&&x>lim)continue;if(x<bd){bd=x;b=r}}
    if(b<0)continue;go++;const a=s+bd,en=a+q;who[i]=b;A[i]=a;W[i]=bd;
    if(V.ok[i]&&en<E){hit[i]=1;h++;if(en<=Math.max(V.crew[i],V.dep[i])+10){early[i]=1;e10++}fr[b]=V.t[i]+E+bd+rest}
    else{if(V.ok[i])back++;const rem=E-s;fr[b]=V.t[i]+Math.max(E,s)+(rem>0?Math.min(rem,bd):0)}
  }
  return {n,h,e10,go,who,S,A,W,hit,early,plan,q,rest,p:100*h/n,p10:100*e10/n,per:go/m/365};
}
window.SIM={run,N};
})();
