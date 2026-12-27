"""Vector figures from local observations. No remote resources or manually drawn data."""
from metrics import *
import os
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'.cache'/'matplotlib'))
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np
OUT=R/'figures'
OUT.mkdir(parents=True,exist_ok=True)
mpl.rcParams.update({'font.family':'DejaVu Sans','font.size':8.7,'axes.titlesize':9,
 'axes.labelsize':8.5,'xtick.labelsize':8,'ytick.labelsize':8,'axes.titleweight':'bold',
 'axes.spines.top':False,'axes.spines.right':False,'axes.edgecolor':'#87939D',
 'axes.titlecolor':'#17283B','text.color':'#17283B','axes.labelcolor':'#17283B',
 'xtick.color':'#38485A','ytick.color':'#38485A','axes.linewidth':.6,
 'pdf.fonttype':42,'ps.fonttype':42,'savefig.facecolor':'white','axes.axisbelow':True})
BLUE='#196282';OCHRE='#C35D24';MUTE='#C3CCD5';GREEN='#127568'
def save(fig,name):
    fig.savefig(OUT/(name+'.pdf'),metadata={'CreationDate':None,'ModDate':None,'Creator':'Matplotlib'},bbox_inches='tight',pad_inches=.035)
    fig.savefig(OUT/(name+'.png'),dpi=240,bbox_inches='tight',pad_inches=.035)
    plt.close(fig)
def decisions():
    scores=index(read(R/'summary.csv'),'method')
    names=['RacerF-under','RacerF-over','RacerF']
    titles=['RacerF under','RacerF over','RacerF combined']
    y=np.arange(len(names))[::-1]
    fig,axes=plt.subplots(1,2,figsize=(6.75,2.34))
    fig.subplots_adjust(top=.75,left=.17,right=.95,bottom=.23,wspace=.27)
    for i,(ax,kind,keys) in enumerate(zip(axes,['Label: race','Label: race-free'],[('tp','fn','unresolved_positive'),('tn','fp','unresolved_negative')])):
        data=np.array([[int(scores[m][k]) for k in keys]for m in names])
        total=data.sum(axis=1)
        start=np.zeros(len(y))
        for k,color in enumerate([BLUE,OCHRE,MUTE]):
            lengths=100*data[:,k]/total
            ax.barh(y,lengths,.59,left=start,color=color,linewidth=0)
            start+=lengths
        for j,yy in enumerate(y):
            ax.text(2.3,yy,f'{data[j,0]}/{total[j]}',va='center',color='white',fontsize=7.7,fontweight='bold')
            ax.text(102.5,yy,str(data[j,1]),va='center',ha='left',color=OCHRE,fontweight='bold',fontsize=8)
        ax.set_title(kind,loc='left',pad=6)
        ax.text(1.018,1.04,'Err.',transform=ax.transAxes,color=OCHRE,fontsize=7.5)
        ax.set_xlim(0,100);ax.set_ylim(-.49,len(y)-.51);ax.set_xticks([0,25,50,75,100])
        ax.set_xlabel('Share of label group (%)')
        ax.set_yticks(y,titles if not i else ['']*len(y))
        ax.spines['left'].set_visible(False);ax.tick_params(axis='y',length=0)
        ax.grid(axis='x',lw=.5,color='#DCE2E6')
    fig.legend(handles=[Patch(fc=c,label=l) for c,l in [(BLUE,'Correct'),(OCHRE,'Incorrect'),(MUTE,'Unresolved')]],
             loc='upper center',bbox_to_anchor=(.56,1.04),ncol=3,frameon=False)
    save(fig,'decisions')
def cav():
    rows=read(L/'faial'/'cav14.csv')
    fig,axes=plt.subplots(1,2,figsize=(6.45,2.37),layout='constrained')
    for ax,(key,unit,denom,color) in zip(axes,[('time_s','Wall time (s)',1,BLUE),('rss_kib','Peak resident memory (MiB)',1024,GREEN)]):
        x=np.sort([float(r[key])/denom for r in rows])
        ax.step(x,np.arange(1,len(x)+1)*100/len(x),where='post',color=color,lw=1.4)
        ax.set_ylim(0,102);ax.set_yticks([0,25,50,75,100]);ax.set_xlabel(unit);ax.set_ylabel('Kernels (%)')
        ax.grid(lw=.5,color='#DCE2E6')
        ax.set_title(f"FaialAA   CAV'14   (n = {len(rows)})",loc='left')
    save(fig,'faial-cost')

def core():
    table=read(R/'goblint'/'table2.csv')
    if any(r['observed_overhead']=='NA' for r in table):
        raise ValueError("Incomplete timing data")
    fig,axes=plt.subplots(1,3,figsize=(6.7,2.61),sharex=True,sharey=True)
    fig.subplots_adjust(top=.77,left=.083,right=.98,bottom=.21,wspace=.14)
    for ax,mode,title in zip(axes,('once','barriers','locked'),('Once','Barriers','Locked creation')):
        sub=[r for r in table if r['mode']==mode]
        y=np.arange(9)[::-1]
        x1=[float(r['paper_overhead']) for r in sub]
        x2=[float(r['observed_overhead']) for r in sub]
        ax.axvline(0,color='#8897A8',lw=.8)
        ax.hlines(y,np.minimum(x1,x2),np.maximum(x1,x2),color='#87939D',lw=1.1)
        ax.scatter(x1,y,marker='o',s=20,color='white',edgecolors=BLUE,lw=1,label='Paper, Table 2',zorder=4)
        ax.scatter(x2,y,marker='D',s=11,color=OCHRE,label='Replication',zorder=5)
        ax.set_title(title,loc='left')
        ax.set_yticks(y,[t['program']for t in sub])
        ax.set_ylim(-.6,8.6)
        ax.spines['left'].set_visible(False)
        ax.tick_params(axis='y',length=0)
        ax.grid(axis='x',lw=.5,color='#DCE2E6')
    axes[1].set_xlabel('Wall-time change from the respective baseline (%)')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.53,1.02))
    save(fig,'coreutils')

if __name__=='__main__':decisions();cav();core()
