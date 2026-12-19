from endpoint import *
from scipy.stats import binomtest
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
P=ROOT/'paper'
models={'default':'Vosk default','short':'Vosk short','long':'Vosk long','ps':'PocketSphinx'}
groups={'human':[None,-.16,0,.32,.8],'synthetic':[None,-.64,0,.32]}
out={};manifest=readjson(E/'inputs.json')['cases']
assert len(set(r['source'] for r in manifest if r['group']=='human'))==32
for m in models:
 rows=readjson(E/(m+'.json'))
 assert len(rows)==len(manifest)==192
 assert all(all(r[k]==v for k,v in e.items()) for r,e in zip(rows,manifest))
 out[m]={}
 for group,gaps in groups.items():
    values=[]
    for gap in gaps:
        rr=[r for r in rows if r['group']==group and r['gap']==gap]
        assert len(rr)==(32 if group=='human' else 8)
        a=[]
        for r in rr:
            early=[h for t,h in r['finals'] if t+.08<=r['end']+1.5 and t>=.64]
            a.append([bool(early),any(r['word'] in h.split() for h in early),any(r['word'] in h.split() for t,h in r['finals']),r['partial']!=None and r['partial']+.08<=r['end']+1.5])
        values.append(np.array(a,dtype=int))
    out[m][group]=np.sum(values,axis=1).tolist()
    if group=='human':
        out[m]['changes']=[]
        for v in values[1:]:
            change=v[:,0]-values[0][:,0];g=int(sum(change>0));l=int(sum(change<0))
            out[m]['changes'].append([g,l,binomtest(g,g+l).pvalue if g+l else 1])
savejson(E/'endpoint_summary.json',out)
print(out)
plt.rcParams.update({'pdf.fonttype':42,'font.size':8,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.6,'font.family':'DejaVu Sans'})
f,axes=plt.subplots(1,2,figsize=(7.4,2.25),sharey=True,layout='constrained')
for j,a in enumerate(axes):
    for (m,l),c,sty in zip(models.items(),['#163f6b','#027d72','#c25129','#724c8d'],['o-','s--','^-.','D:']):
        y=np.array(out[m]['human'])[:,j]*100/32
        a.plot(range(1,5),y[1:],sty,color=c,ms=4,label=l)
        a.plot([0],y[:1],sty[0],color=c,ms=4)
    a.set_xticks(range(5),['Clean','−160','0','320','800'])
    a.set_ylim(-4,105);a.grid(axis='y',lw=.45,color='#ced9e1');a.set_axisbelow(True)
    a.set_title(['(a)   Nonempty final output','(b)   Final output contains “stop”'][j],fontsize=9,loc='left',weight='bold',color='#183652')
    a.set_xlabel('Competitor onset relative to target end (ms)')
axes[0].set_ylabel('By deadline (%)')
f.legend(*axes[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,-.17),ncol=4,frameon=False)
f.savefig(P/'figures/endpoints.pdf',bbox_inches='tight',pad_inches=.03)
f.savefig(P/'figures/endpoints.png',bbox_inches='tight',pad_inches=.03,dpi=160)
table=[r'\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}lrrrrr@{}}',r'\toprule',r'Configuration & Clean & -160 & 0 & 320 & 800\\',r'\midrule']
for m,name in models.items():table.append(name+' & '+' & '.join(f'{a}/{b}' for a,b,_,_ in out[m]['human'])+r'\\')
table.extend([r'\bottomrule',r'\end{tabular*}'])
(P/'tables/endpoints.tex').write_text('\n'.join(table))
