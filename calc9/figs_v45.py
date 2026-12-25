"""Fig.1 v43: (a) 특수대응단 (b) 새 거점 지도, (c) 출동 범위별, (d) 대수별(본부 안 출동 / 관할만). 인수: 자료 폴더, 저장 파일"""
import sys,os,json,numpy as np,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from matplotlib.patches import Polygon; from matplotlib.collections import PatchCollection
D,OUTF=sys.argv[1:3]; os.chdir(D); sys.path.insert(0,'.')
exec(open('run9b.py').read().split("lim(1); O=best(Gt,40); O3")[0])   # 관할 표와 계산기
B9=json.load(open('out9b.json')); Z=np.load('fig9.npz'); O=np.load('plans9b.npz')['관할']
own_c=B9['관할만 세팅 분별']; assert abs(own_c[5]-B9['표']['관할만']['기준'])<.051
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':8}); polys=[]
for f in json.load(open('prov.json'))['features']:
    g=f['geometry']
    for poly in ([g['coordinates']] if g['type']=='Polygon' else g['coordinates']): polys.append(np.array(poly[0]))
def panel(ax,key,la,lo,t):
    ax.add_collection(PatchCollection([Polygon(p,closed=True) for p in polys],facecolor='#fafafa',edgecolor='#8a8a8a',linewidth=.3)); ax.set_xlim(125.85,129.65); ax.set_ylim(33.1,38.62); ax.set_aspect(1.2); ax.axis('off')
    n=Z['n']; r=Z[key]/np.maximum(n,1); s=1.6+6*np.sqrt(n/n.max())
    for k,c,l in (((r<.3),'#cfcfcf','<30%'),((r>=.3)&(r<.5),'#f08a00','30–50%'),(r>=.5,'#0b3d91','≥50%')): q=k&(n>0); ax.scatter(C.lon[q],C.lat[q],s=s[q],c=c,lw=0,label=l)
    ax.scatter(lo,la,s=11,marker='^',c='#fff200',edgecolor='#000',lw=.45,label='robot base',zorder=5); ax.set_title(t+f': {100*Z[key].sum()/n.sum():.1f}%',fontsize=7.9,pad=2)
fig=plt.figure(figsize=(6.7,1.95),dpi=400); w_=.196; axs=[fig.add_axes([.012+i*(w_+.004),.12,w_,.79]) for i in range(2)]
panel(axs[0],'특수40대',SP.lat,SP.lon,'(a) Special units'); panel(axs[1],'새',S.lat[N],S.lon[N],'(b) 40 stations')
h,l=axs[1].get_legend_handles_labels(); od=[2,1,0,3]; fig.legend([h[i] for i in od],[l[i] for i in od],loc='lower left',bbox_to_anchor=(.004,-.012),ncol=4,fontsize=8,frameon=False,markerscale=1.7,handletextpad=.0,columnspacing=.6,borderaxespad=0)
def deco(ax):
    ax.tick_params(labelsize=8,length=2,width=.5,pad=1.5); ax.set_ylim(0,100); ax.set_yticks([0,20,40,60,80,100])
    for z in ('top','right'): ax.spines[z].set_visible(False)
    for z in ('left','bottom'): ax.spines[z].set_linewidth(.6)
B_,Rr,G_,O_='#0b3d91','#b3123a','#6B6B6B','#8a5200'; I9=json.load(open('out9i.json'))['상한별 [전체, 1시간 넘게]']; T10=json.load(open('out9j.json'))['편도 상한별 10분 안']; K9=json.load(open('out9k.json'))['특수']; x=list(range(0,95,5)); ax=fig.add_axes([.470,.205,.215,.68]); X1=[int(m) for m in T10]
ax.plot(X1,[T10[str(m)] for m in X1],color=Rr,lw=1.9,ls=(0,(4,1.2))); ax.plot(x,[I9[str(m)][0] for m in x],color=B_,lw=1.9)
for v,c in ((K9['십분안'],Rr),(K9['닿음'],B_)): ax.plot([0,92],[v,v],color=c,lw=.9,ls=(0,(1,1.4)))
ax.text(36,49.5,'before out',fontsize=7.8,color=B_,va='bottom'); ax.text(21,14.6,'within 10 min of crew',fontsize=7.6,color=Rr,va='center'); ax.plot([10],[T10['10']],'o',color='#111',ms=4.2,zorder=5)
deco(ax); ax.set_ylim(0,60); ax.set_yticks([0,20,40,60]); ax.set_xlim(0,92); ax.set_xticks([0,10,30,60,90]); ax.set_xlabel('One-way limit (min)',fontsize=8.4,labelpad=1.5); ax.set_ylabel('Fires reached (%)',fontsize=8.2,labelpad=1); fig.text(.578,.918,'(c) By dispatch range',ha='center',va='bottom',fontsize=8.6)
a={int(k):v for k,v in W['곡선'].items()}; b={int(k):v for k,v in B9['관할만 곡선'].items()}; q=B9['관할만으로 같아지는 대수']; v=a[40]
ax=fig.add_axes([.765,.205,.220,.68]); ax.plot(sorted(a),[a[k] for k in sorted(a)],color=B_,lw=1.9); ax.plot(sorted(b),[b[k] for k in sorted(b)],color=O_,lw=1.6,ls=(0,(5,1,1,1))); ax.plot([40,q],[v,b[q]],color='#111',lw=.9,ls=(0,(2,1.5))); ax.plot([40,q],[v,b[q]],'o',ms=3.6,color='#111')
ax.text(50,72,'anywhere in province',fontsize=7.8,color=B_); ax.text(98,26,'own district only',fontsize=7.8,color=O_); ax.text(98,3,f'{q} robots\nto match 40',fontsize=7.8)
deco(ax); ax.set_ylim(0,80); ax.set_yticks([0,20,40,60,80]); ax.set_xlim(10,245); ax.set_xticks([40,q,242]); ax.set_xlabel('Number of robots',fontsize=8.4,labelpad=1.5); fig.text(.875,.918,'(d) By number of robots',ha='center',va='bottom',fontsize=8.3)
fig.savefig(OUTF); plt.close(fig); print('ok',q)
