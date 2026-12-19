from illustrate import *
s=readjson(D/'summary.json');sel=readjson(D/'selection.json');pair=readjson(D/'paired.json')
labels={'I0':'Immediate','I320':'Grace 320','I640':'Grace 640','I1280':'Grace 1280','All':'Unfiltered','F':'Arrival','Grace':'Arrival + 1280','FE':'Arrival / segment','T':'Aligned','TE':'Aligned / segment','Dual':'Dual path'}
def fmt(v):return '--' if v is None else f'{v:.1f}'
table=[r'\begin{tabular*}{\textwidth}{@{\extracolsep{\fill}}lrrrrrrrrrr@{}}',r'\toprule',r'& &\multicolumn{3}{c}{Action (\%)} & \multicolumn{3}{c}{Transcript (\%)} &\multicolumn{2}{c}{Combined (\%)} & Lag\\',r'\cmidrule(lr){3-5}\cmidrule(lr){6-8}\cmidrule(lr){9-10}',r'Interface & $\theta$ & Acc.$\uparrow$ & Timely$\uparrow$ & False$\downarrow$ & City$\uparrow$ & Leak$\downarrow$ & WER$\downarrow$ & Joint$\uparrow$ & Pair$\uparrow$ & (s)\\']
for m,l in labels.items():
 if m in ['I0','All','Dual']:table.append(r'\midrule')
 r=s['mix'][m]
 table.append(' & '.join([l,f"{sel['pick'][m]:.2f}"]+[fmt(r[k]) for k in ['action','timely','false','slot','leak','wer','joint','pair']]+['--' if r['lag']==None else f"{r['lag']:.2f}"])+r'\\')
table.extend([r'\bottomrule',r'\end{tabular*}'])
(ROOT/'paper/tables/boundary.tex').write_text('\n'.join(table))
f,axes=plt.subplots(1,3,figsize=(7.9,2.2),layout='constrained')
for ax,(groups,k,title,xl) in zip(axes,[(['o-0.64','o0','o0.32'],'joint','(a)   Joint success','Competitor onset (ms)'),(['s-5','s0','s5'],'slot','(b)   City retention','Nominal SIR (dB)'),(['mix','delay320','delay640'],'timely','(c)   Timely stops','Added ASR delay (ms)')]):
 for m,c,sty in [('I0',grey,'o--'),('I1280',red,'s-.'),('T',teal,'^-'),('Dual',blue,'x:')]:
    if k=='timely' and m=='Dual':continue
    ax.plot([0,1,2],[s[g][m][k] for g in groups],sty,c=c,label=labels[m],lw=1.4,ms=5)
 ax.set_xticks([0,1,2],[[-640,0,320],[-5,0,5],[0,320,640]][list(axes).index(ax)])
 ax.set(ylim=(-4,104),xlabel=xl,yticks=[0,25,50,75,100]);ax.set_title(title,loc='left',fontsize=8.5,weight='bold')
 ax.grid(axis='y',lw=.45,color='#d2dce5');ax.set_axisbelow(True)
axes[0].set_ylabel('Rate (%)')
f.legend(*axes[0].get_legend_handles_labels(),loc='lower center',ncol=4,frameon=False,bbox_to_anchor=(.5,-.17))
save(f,'profiles')
f,a=plt.subplots(figsize=(3.6,1.94))
for j,(base,b) in enumerate([('F','T'),('Grace','T'),('I0','Dual'),('All','T')]):
 for k,c,off,marker in [('hit',teal,.115,'o'),('joint',blue,-.115,'s')]:
    _,_,v,l,h=pair[base+'_'+b+'_'+k]
    a.plot([l,h],[3-j+off]*2,lw=1.4,c=c)
    a.plot(v,3-j+off,marker,c=c,ms=4,label=('City' if k=='hit' else 'Joint') if not j else None)
a.set_yticks([3,2,1,0],['Aligned vs arrival','Aligned vs +1280','Dual vs immediate','Aligned vs all'])
a.axvline(0,c=grey,lw=.8,ls='--');a.set_xlabel('Paired change (percentage points)')
a.legend(loc='lower center',bbox_to_anchor=(.5,1),ncol=2,frameon=False);a.set_ylim(-.45,3.45)
save(f,'intervals')
