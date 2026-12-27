import os,json,numpy as np,matplotlib.pyplot as plt
from PIL import Image
V='/home/claude/kspaiw27/데이터/v10/'; O17=json.load(open(V+'out17.json')); Bl='#1f5fa8'
def draw62(out,FW=6.7,FH=1.55):
    apply_figure_style(sizes=(8,7.5,7),font='Liberation Sans'); plt.rcParams['savefig.bbox']='standard'
    fig=plt.figure(figsize=(FW,FH),dpi=400); pw_=1.60; bt,ht=.265,.60
    y0,h2,gap=.015,.63,.03; h1=FH-.150-y0*FH-h2-gap
    mp=Image.open(MAPIMG).convert('RGB'); w_=1360; mp=mp.crop((640,235,640+w_,235+int(w_*h1/pw_))); a1=fig.add_axes([0,y0+(h2+gap)/FH,pw_/FW,h1/FH]); a1.imshow(mp,aspect='auto'); a1.axis('off')
    sc=Image.open(SCNIMG).convert('RGB'); hh_=int(1280*h2/pw_); sc=sc.crop((0,794-hh_,1280,794)); a2=fig.add_axes([0,y0,pw_/FW,h2/FH]); a2.imshow(sc,aspect='auto'); a2.axis('off')
    tt=lambda x,s:fig.text(x,.995,s,ha='left',va='top',fontsize=8)
    tt(0,'(a) 4D system'); tt(.258,'(b) Dispatch range'); tt(.508,'(c) Work and arrival'); tt(.768,'(d) Gain by year')
    def deco(a): a.tick_params(labelsize=7,length=2.5,pad=1.5)
    b=fig.add_axes([.300,bt,.176,ht]); G=O17['범위']['값'][HQF]; ed=[0,10,15,25,40,60,90,120]
    for u,nm,col,ls,x,y in USE62: b.stairs(np.array(G[u]),ed,baseline=None,color=col,lw=1.5,ls=ls); b.text(x,y,nm,fontsize=7,color=col,ha='right',va='center')
    b.set_xlim(0,120); b.set_ylim(0,YB); b.set_xticks([0,30,60,90,120]); b.set_yticks(range(0,YB+1,30)); b.set_xlabel('Minutes after call',fontsize=7.5,labelpad=1.5); b.set_ylabel('One-way drive (min)',fontsize=7.5,labelpad=1); deco(b)
    c=fig.add_axes([.560,bt,.176,ht]); q=O17['곡선']; T=O17['표']; ks=sorted(q,key=float); ex=np.array([q[k]['d20'] for k in ks]); wy=np.array([q[k]['활동'] for k in ks])/1000
    c.plot(ex,wy,'-',color=Bl,lw=1.4,zorder=2); c.plot(ex,wy,'o',ms=2.4,color='white',mec=Bl,mew=.8,zorder=3); t=T['Z식']; c.plot(t['d20'],t['활동']/1000,'o',ms=5.5,color=Bl,mec='white',mew=.6,zorder=5)
    f,m,z=T['Z고정'],T['C고정'],T['Z2단계']; c.plot(f['d20'],f['활동']/1000,'s',ms=4.5,color='#111',zorder=4); c.plot(m['d20'],m['활동']/1000,'D',ms=4,color='#b3401f',zorder=4)
    for x,y,s,h,cl in TXC: c.text(x,y,s,fontsize=7,ha=h,va='center',color=cl)
    c.set_xlim(*XLC); c.set_ylim(2.7,3.5); c.set_xticks(XTC); c.set_yticks([2.8,3.0,3.2,3.4]); c.set_xlabel('Arrivals within 20 min (%)',fontsize=7.5,labelpad=1.5); c.set_ylabel('Work (1000 h)',fontsize=7.5,labelpad=1.5); deco(c)
    d=fig.add_axes([.812,bt,.182,ht]); H=O17['해별시간']; ys=sorted(H)
    for r,y in enumerate(ys):
        h=H[y]; b0=h['기존고정']; p=0
        for (a_,b_),col,hc in zip((('기존고정','고정'),('고정','표'),('표','식')),('#b9c0c5',Bl,'#e0a030'),(None,None,'////')): v=100*(h[b_]-h[a_])/b0; d.bar(r,v,bottom=p,width=.66,color=col,hatch=hc,edgecolor='white' if hc else col,linewidth=0); p+=v
    d.set_xticks(range(len(ys)),["'"+y[2:] for y in ys]); d.set_xlim(-.55,len(ys)-.45); d.set_ylim(0,YD); d.set_yticks(range(0,YD,5)); d.set_xlabel('Test year',fontsize=7.5,labelpad=1.5); d.set_ylabel('Work (%)',fontsize=7.5,labelpad=1.5); deco(d); d.tick_params(axis='x',length=0)
    for x,y,s,cl in TXD: d.text(x,y,s,fontsize=7,ha='left',va='center',color=cl)
    fig.savefig(out); return fig
