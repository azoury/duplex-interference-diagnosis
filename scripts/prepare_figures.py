from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,FancyArrowPatch
root=Path(__file__).resolve().parents[1];out=root/'paper/figures';out.mkdir(parents=True,exist_ok=True)
fig,ax=plt.subplots(figsize=(6.8,2.15));ax.set_xlim(0,10);ax.set_ylim(0,3);ax.axis('off')
boxes=[(.1,1.2,1.5,.9,'Mixed speech\n+ reference'),(2.0,1.2,2.0,.9,'Vosk transcript\nWeSpeaker scores'),(4.5,1.2,1.5,.9,'Admitted\ntext'),(6.5,1.2,1.4,.9,'Yield / hold\npolicy'),(8.4,1.2,1.5,.9,'Stop command\n+ fixed tail')]
for x,y,w,h,t in boxes:
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.02',linewidth=.8,edgecolor='#315a85',facecolor='#eef3f8'));ax.text(x+w/2,y+h/2,t,ha='center',va='center',fontsize=8)
for x0,x1 in [(1.6,2.0),(4.0,4.5),(6.0,6.5),(7.9,8.4)]:ax.add_patch(FancyArrowPatch((x0,1.65),(x1,1.65),arrowstyle='-|>',mutation_scale=11,color='#315a85'))
ax.text(5.25,.55,'Privileged reference text\nreleased after clause ends',ha='center',fontsize=7,color='#9b5a22');ax.annotate('',xy=(5.25,1.16),xytext=(5.25,.91),arrowprops={'arrowstyle':'->','color':'#9b5a22'})
ax.text(7.2,2.65,'Actual policy comparison:\nlexical vs learned, identical text',ha='center',fontsize=7,color='#266e62');ax.annotate('',xy=(7.2,2.13),xytext=(7.2,2.35),arrowprops={'arrowstyle':'->','color':'#266e62'})
ax.text(1.9,.5,'No waveform separation\nNo future-audio access',ha='center',fontsize=7)
fig.tight_layout(pad=.1);fig.savefig(out/'pipeline.pdf');fig.savefig(out/'pipeline.png',dpi=200)
